"""Metin biçimleri. Her biçim tek bir fonksiyondur:

    isle(ham: bytes, fn, ad: str, ayar: dict) -> bytes

Dosyadaki her metin için sırayla fn(anahtar, en, simdiki, tur, kim) çağırır ve dönen metni yerine yazar.
  en: çevrilecek asıl metin    simdiki: hedef yerde şu an duran metin (çoğu biçimde en ile aynı)
  tur: 'ui' | 'diyalog' | 'ad' | 'aciklama'    kim: biliniyorsa konuşan kişi
Çıkarma, uygulama ve doğrulama aynı fonksiyonu kullandığı için birbirinden sapamaz.
"""
import codecs, csv, hashlib, importlib.util, io, json, os, re


def coz(ham, ayar):
    """bytes -> (metin, geri çevirici)"""
    for bom, k in ((codecs.BOM_UTF8, 'utf-8'), (codecs.BOM_UTF16_LE, 'utf-16-le'), (codecs.BOM_UTF16_BE, 'utf-16-be')):
        if ham.startswith(bom):
            return ham[len(bom):].decode(k), lambda s: bom + s.encode(k)
    k = ayar.get('kodlama', 'utf-8')
    return ham.decode(k), lambda s: s.encode(k)


# ---------- JSON ----------
def _json_yaz(eski, veri):
    m = re.search(r'\n([ \t]+)\S', eski)
    ascii_ = eski.isascii() and '\\u' in eski
    if m:
        s = json.dumps(veri, ensure_ascii=ascii_, indent=m.group(1))
    else:
        s = json.dumps(veri, ensure_ascii=ascii_, separators=(',', ': ' if re.search(r'": ', eski) else ':'))
    if eski.endswith('\n'):
        s += '\n'
    return s.replace('\n', '\r\n') if '\r\n' in eski else s


def json_isle(ham, fn, ad, ayar):
    """Bütün metin değerleri. ayar['json_anahtar'] verilirse yalnızca yolu bu desene uyanlar."""
    metin, geri = coz(ham, ayar)
    veri = json.loads(metin)
    desen = re.compile(ayar.get('json_anahtar', ''))

    def gez(v, yol):
        if isinstance(v, dict):
            return {k: gez(x, yol + '/' + k) for k, x in v.items()}
        if isinstance(v, list):
            return [gez(x, '%s/%d' % (yol, i)) for i, x in enumerate(v)]
        if isinstance(v, str) and desen.search(yol):
            return fn(yol, v, v, 'ui', '')
        return v
    yeni = gez(veri, '')
    return ham if yeni == veri else geri(_json_yaz(metin, yeni))


# ---------- RPG Maker MV / MZ ----------
_RPG = {
    'Actors': [('name', 'ad'), ('nickname', 'ad'), ('profile', 'aciklama')],
    'Classes': [('name', 'ad')], 'Enemies': [('name', 'ad')],
    'Items': [('name', 'ad'), ('description', 'aciklama')],
    'Weapons': [('name', 'ad'), ('description', 'aciklama')],
    'Armors': [('name', 'ad'), ('description', 'aciklama')],
    'Skills': [('name', 'ad'), ('description', 'aciklama'), ('message1', 'ui'), ('message2', 'ui')],
    'States': [('name', 'ad'), ('message1', 'ui'), ('message2', 'ui'), ('message3', 'ui'), ('message4', 'ui')],
}


def rpgmaker_isle(ham, fn, ad, ayar):
    """data/*.json. 'note' alanlarına, anahtar/değişken adlarına ve eklenti komutlarına dokunmaz."""
    metin, geri = coz(ham, ayar)
    veri = json.loads(metin)
    eski = json.dumps(veri)
    tur = os.path.splitext(os.path.basename(ad))[0]

    def komutlar(L, yol):
        o, i, kim = [], 0, ''
        while i < len(L):
            c = L[i]
            k, p, y = c.get('code'), c.get('parameters', []), '%s/%d' % (yol, i)
            if k in (401, 405):   # art arda gelen satırlar tek mesajdır
                j = i
                while j < len(L) and L[j].get('code') == k:
                    j += 1
                s = '\n'.join(str(x['parameters'][0]) for x in L[i:j])
                o += [dict(c, parameters=[t]) for t in fn(y, s, s, 'diyalog', kim).split('\n')]
                i = j
                continue
            if k == 101:
                kim = p[4] if len(p) > 4 else ''
                if kim:
                    c = dict(c, parameters=p[:4] + [fn(y, kim, kim, 'ad', '')] + p[5:])
            elif k == 102:
                c = dict(c, parameters=[[fn('%s/%d' % (y, n), s, s, 'ui', '') for n, s in enumerate(p[0])]] + p[1:])
            elif k in (320, 324, 325) and len(p) > 1 and isinstance(p[1], str):
                c = dict(c, parameters=[p[0], fn(y, p[1], p[1], 'aciklama' if k == 325 else 'ad', '')] + p[2:])
            o.append(c)
            i += 1
        return o

    def alan(o, a, t, yol):
        if isinstance(o.get(a), str):
            o[a] = fn('%s/%s' % (yol, a), o[a], o[a], t, '')

    if tur in _RPG:
        for i, o in enumerate(veri):
            for a, t in _RPG[tur] if o else []:
                alan(o, a, t, str(i))
    elif tur == 'CommonEvents':
        for i, o in enumerate(veri):
            if o:
                o['list'] = komutlar(o['list'], str(i))
    elif tur == 'Troops' or re.fullmatch(r'Map\d+', tur):
        if tur != 'Troops':
            alan(veri, 'displayName', 'ad', '')
        for i, o in enumerate(veri if tur == 'Troops' else veri['events']):
            for n, s in enumerate(o['pages'] if o else []):
                s['list'] = komutlar(s['list'], '%d/%d' % (i, n))
    elif tur == 'System':
        for a in ('gameTitle', 'currencyUnit'):
            alan(veri, a, 'ad', '')
        for a in ('elements', 'skillTypes', 'weaponTypes', 'armorTypes', 'equipTypes'):
            if a in veri:
                veri[a] = [fn('%s/%d' % (a, i), s, s, 'ui', '') if s else s for i, s in enumerate(veri[a])]
        for g, v in veri.get('terms', {}).items():
            for i in (range(len(v)) if isinstance(v, list) else list(v)):
                if v[i]:
                    v[i] = fn('terms/%s/%s' % (g, i), v[i], v[i], 'ui', '')
    return ham if json.dumps(veri) == eski else geri(_json_yaz(metin, veri))


# ---------- Ren'Py çeviri dosyaları (game/tl/<dil>/*.rpy) ----------
_DIZGI = r'"((?:[^"\\]|\\.)*)"'
_SOYLE = re.compile(r'^(\s+)((?:"(?:[^"\\]|\\.)*"|[\w.@ -]+?)\s+)?' + _DIZGI)


def renpy_isle(ham, fn, ad, ayar):
    metin, geri = coz(ham, ayar)
    ac = lambda s: re.sub(r'\\(.)', lambda m: '"' if m[1] == '"' else m[0], s)
    kapa = lambda s: re.sub(r'\\.|"', lambda m: '\\"' if m[0] == '"' else m[0], s).replace('\n', '\\n')
    satirlar = metin.split('\n')
    mod = kimlik = ''
    sira, no, asil = [], 0, None

    def soyle(s):
        m = _SOYLE.match(s)
        return None if not m or (m[2] or '').split(' ')[0] in ('voice', 'play', 'queue', 'old', 'new') else m

    for n, s in enumerate(satirlar):
        b = re.match(r'translate\s+\w+\s+(\w+)\s*:', s)
        if b:
            kimlik, sira, no = b[1], [], 0
            mod = 'metin' if kimlik == 'strings' else '' if kimlik in ('python', 'style') else 'diyalog'
        elif s.strip() and not s[0].isspace() and s[0] != '#':
            mod = ''
        elif mod == 'metin':
            m = re.match(r'\s+(old|new)\s+' + _DIZGI, s)
            if m and m[1] == 'old':
                asil = ac(m[2])
            elif m and asil is not None:
                k = 'metin:' + hashlib.sha1(asil.encode()).hexdigest()[:10]
                satirlar[n] = s[:m.start(2)] + kapa(fn(k, asil, ac(m[2]), 'ui', '')) + s[m.end(2):]
                asil = None
        elif mod == 'diyalog':
            y = re.match(r'(\s+)#\s?(.*)', s)
            if y:
                m = soyle('    ' + y[2])
                if m:
                    sira.append((ac(m[3]), (m[2] or '').strip().strip('"')))
                continue
            m = soyle(s)
            if m and sira:
                en, kim = sira.pop(0)
                satirlar[n] = s[:m.start(3)] + kapa(fn('%s/%d' % (kimlik, no), en, ac(m[3]), 'diyalog', kim)) + s[m.end(3):]
                no += 1
    return geri('\n'.join(satirlar))


# ---------- CSV / TSV ----------
def csv_isle(ham, fn, ad, ayar):
    """ayar['csv'] = {"kaynak": "source", "hedef": "target", "anahtar": "key", "ayrac": ","}"""
    metin, geri = coz(ham, ayar)
    c = ayar.get('csv', {})
    ayrac = c.get('ayrac') or ('\t' if ad.lower().endswith('.tsv') else ',')
    R = list(csv.reader(io.StringIO(metin, newline=''), delimiter=ayrac))
    bas = R[0]
    for z in ('kaynak', 'hedef', 'anahtar'):
        if c.get(z) and c[z] not in bas:
            raise ValueError('%s: %r sutunu yok. Sutunlar: %s' % (ad, c[z], bas))
    if not c.get('kaynak'):
        raise ValueError('%s: ayar.json icinde csv.kaynak gerekli. Sutunlar: %s' % (ad, bas))
    k, h = bas.index(c['kaynak']), bas.index(c.get('hedef') or c['kaynak'])
    a = bas.index(c['anahtar']) if c.get('anahtar') else None
    degisti = False
    for n, r in enumerate(R[1:], 1):
        if len(r) <= max(k, h):
            continue
        y = fn(r[a] if a is not None else str(n), r[k], r[h], 'ui', '')
        degisti |= y != r[h]
        r[h] = y
    if not degisti:
        return ham
    o = io.StringIO(newline='')
    csv.writer(o, delimiter=ayrac, lineterminator='\r\n' if '\r\n' in metin else '\n').writerows(R)
    return geri(o.getvalue())


# ---------- SRT / VTT ----------
def altyazi_isle(ham, fn, ad, ayar):
    metin, geri = coz(ham, ayar)
    son = '\r\n' if '\r\n' in metin else '\n'
    L, o, i, no = metin.split(son), [], 0, 0
    while i < len(L):
        o.append(L[i])
        i += 1
        if '-->' in o[-1]:
            j = i
            while j < len(L) and L[j].strip():
                j += 1
            if j > i:
                s = '\n'.join(L[i:j])
                o += fn(str(no), s, s, 'diyalog', '').split('\n')
            i, no = j, no + 1
    return geri(son.join(o))


# ---------- XUnity.AutoTranslator (Asıl=Çeviri) ----------
def xunity_isle(ham, fn, ad, ayar):
    metin, geri = coz(ham, ayar)
    L = metin.split('\n')
    for n, s in enumerate(L):
        r = '\r' if s.endswith('\r') else ''
        m = re.match(r'((?:[^=\\]|\\.)+)=(.*)$', s[:len(s) - len(r)])
        if not m or s.startswith('//'):
            continue
        ac = lambda v: v.replace('\\=', '=').replace('\\n', '\n')
        en = ac(m[1])
        k = hashlib.sha1(en.encode()).hexdigest()[:10]
        y = fn(k, en, ac(m[2]), 'ui', '')
        L[n] = m[1] + '=' + y.replace('=', '\\=').replace('\n', '\\n') + r
    return geri('\n'.join(L))


BICIM = dict(json=json_isle, rpgmaker=rpgmaker_isle, renpy=renpy_isle, csv=csv_isle, altyazi=altyazi_isle, xunity=xunity_isle)


def sec(ad, is_):
    """'ozel:cozucu.py' -> çalışma klasöründeki cozucu.py dosyasının isle fonksiyonu."""
    if ad.startswith('ozel:'):
        yol = os.path.join(is_, ad[5:])
        s = importlib.util.spec_from_file_location('ozel_bicim', yol)
        m = importlib.util.module_from_spec(s)
        s.loader.exec_module(m)
        return m.isle
    if ad not in BICIM:
        raise SystemExit('Bilinmeyen bicim %r. Olanlar: %s, ozel:<dosya.py>' % (ad, ', '.join(BICIM)))
    return BICIM[ad]
