"""Çevirinin tamamını denetler, hiçbir şeyi değiştirmez.   denetle.py <is> [örnek sayısı]

HATA: oyunu bozabilir ya da eksik kalmıştır, çıkış kodu 1. UYARI: bakılması gerekir, yanlış olmayabilir.
"""
import collections, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ortak import ayar_oku, ceviri_bul, hata, kod_deseni, kucuk, oku

ING = re.compile(r"\b(the|and|you|your|with|this|that|have|are|is|was|what|from|will|they|get|for)\b", re.I)


def denetle(kaynak, ceviri, ayar):
    desen, bul = kod_deseni(ayar), ceviri_bul(ceviri, kaynak)
    duz = lambda s: desen.sub(' ', s)
    H, U = collections.defaultdict(list), collections.defaultdict(list)
    adlar = {a.lower() for a in ayar.get('ozel_adlar', [])}
    sozluk = [(re.compile(r'\b%s' % re.escape(k), re.I), [kucuk(s) for s in ([v] if isinstance(v, str) else v)])
              for k, v in ayar.get('sozluk', {}).items()]
    en_uzun = collections.Counter()
    for x in kaynak:
        en_uzun[x['tur']] = max(en_uzun[x['tur']], max(len(duz(s)) for s in x['en'].split('\n')))
    ayni, gorulen, metin = collections.defaultdict(set), set(), []
    for x in kaynak:
        en, tr = x['en'], bul(x)
        if tr is not None:
            ayni[en].add(tr)
        if (x['tur'], en, tr) in gorulen:
            continue
        gorulen.add((x['tur'], en, tr))
        if tr is None:
            H['çevrilmemiş'].append((x, ''))
            continue
        metin.append(tr)
        h = hata(en, tr, desen)
        if h:
            H[h.split(':')[0]].append((x, tr))
        e, t = duz(en), duz(tr)
        ekle = lambda ad: U[ad].append((x, tr))
        if len(ING.findall(t)) >= 2:
            ekle('İngilizce kalmış olabilir')
        if tr == en and en.strip().lower() not in adlar and len(re.findall('[A-Za-z]{3,}', e)) > 2:
            ekle('aslıyla aynı')
        if x['tur'] in ('ui', 'ad') and len(t) > max(len(e) * 1.45, len(e) + 8):
            ekle('arayüz için uzun')
        if x['tur'] not in ('ui', 'ad') and len(t) > len(e) * 1.7 + 12:
            ekle('altyazı için uzun')
        if '\n' in en and max(len(duz(s)) for s in tr.split('\n')) > en_uzun[x['tur']]:
            ekle('satır, oyundaki en uzun satırdan uzun')
        if len(e) > 25 and len(t) < len(e) * .45:
            ekle('çok kısa, eksik çeviri olabilir')
        if len(re.findall('[A-Z]', e)) > 3 and e.isupper() and not t.isupper():
            ekle('BÜYÜK HARF korunmamış')
        if re.search(r'[A-ZÇĞİÖŞÜ]{4,}[\'’][a-zçğıöşü]', t):
            ekle('büyük harfli kelimede küçük ek')
        for m in desen.finditer(tr):
            k = m.group(0)
            if re.match(r"[\'’][a-zçğıöşü]{1,4}\b", tr[m.end():], re.I) and not k.startswith(('<', '\\')) \
                    and not (ayar.get('motor') == 'renpy' and k.startswith('{')):
                ekle('değişkene ek yapıştırılmış')
                break
        for k, v in sozluk:
            if k.search(e) and not any(s in kucuk(t) for s in v):
                ekle('sözlüğe uymuyor: ' + k.pattern[2:])
    for en, s in ayni.items():
        if len(s) > 1:
            U['aynı metin farklı çevrilmiş'].append((dict(id='', yer='', en=en), ' | '.join(sorted(s)[:4])))
    butun = ''.join(metin)
    if len(butun) > 500 and not re.search('[ğışĞİŞ]', butun):
        H['metnin tamamında ğ, ı, ş hiç yok (Türkçe harfler düşmüş)'].append((dict(id='', yer='', en=''), ''))
    return H, U, len(metin)


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    is_, n = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 8
    H, U, adet = denetle(oku(os.path.join(is_, 'kaynak.json')), oku(os.path.join(is_, 'ceviri.json'), {}), ayar_oku(is_))
    print('denetlenen tekrarsiz ceviri', adet)
    for ad, D in (('HATA', H), ('UYARI', U)):
        for k in sorted(D, key=lambda k: -len(D[k])):
            print('\n%s  %s: %d' % (ad, k, len(D[k])))
            for x, t in D[k][:n]:
                print('  %s %s\n     EN %r\n     TR %r' % (x['id'], x['yer'][:70], x['en'][:160], t[:160]))
    print('\nSONUC: %d hata, %d uyari' % (sum(map(len, H.values())), sum(map(len, U.values()))))
    sys.exit(1 if H else 0)
