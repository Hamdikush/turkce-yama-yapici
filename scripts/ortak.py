"""Ortak yardımcılar: ayar, dosya okuma/yazma, kod (değişken/etiket) denetimi."""
import collections, hashlib, json, os, re, sys

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, 'reconfigure'):
        _s.reconfigure(encoding='utf-8', errors='replace')

TURKCE = 'çğıöşüÇĞİÖŞÜ'
HARF = set('abcçdefgğhıijklmnoöprsştuüvyzqwxâîûABCÇDEFGĞHIİJKLMNOÖPRSŞTUÜVYZQWXÂÎÛ')
KOD = [
    r'%\d+:\w+',                                  # %0:BUTTON03
    r'%(?:\d+\$)?[-+0#]*\d*(?:\.\d+)?[sdifuxXcgeE@](?![A-Za-zçğıöşü])',  # %s %d %1$s %.2f
    r'\$?\{[^{}\n]*\}',                           # {0} {isim} ${x} {b}
    r'</?[A-Za-z][^<>\n]*>',                      # <color=red> </b>
    r'\\[A-Za-z]+\[[^\]\n]*\]',                   # \V[1] \C[2]
    r'\\[^\w\s"\']',                              # \. \| \!
    r'\\n',                                       # metin içinde yazılı \n
]
MOTOR_KOD = {
    'renpy': [r'\[[A-Za-z_][^\[\]\n]*\]'],         # [oyuncu] [puan!t]
    'rpgmaker': [r'%[1-9](?!\d)'],               # %1. Başka motorda "%5 indirim" ile karışır
}


def oku(yol, yoksa=None):
    if yoksa is not None and not os.path.exists(yol):
        return yoksa
    with open(yol, encoding='utf-8-sig') as f:
        return json.load(f)


def yaz(yol, veri):
    """Yarım dosya kalmasın diye önce geçici dosyaya yazar."""
    os.makedirs(os.path.dirname(os.path.abspath(yol)), exist_ok=True)
    with open(yol + '.tmp', 'w', encoding='utf-8') as f:
        json.dump(veri, f, ensure_ascii=False, indent=1)
    os.replace(yol + '.tmp', yol)


def ayar_oku(is_):
    yol = os.path.join(is_, 'ayar.json')
    if not os.path.exists(yol):
        sys.exit('ayar.json yok: %s\nOrnek icin skill klasorundeki ayar.ornek.json dosyasina bak.' % yol)
    a = oku(yol)
    if not os.path.isdir(a.get('oyun_klasoru', '')):
        sys.exit('oyun_klasoru bulunamadi: %r' % a.get('oyun_klasoru'))
    if os.path.commonpath([os.path.realpath(is_), os.path.realpath(a['oyun_klasoru'])]) == os.path.realpath(a['oyun_klasoru']):
        sys.exit('Calisma klasoru oyun klasorunun icinde olamaz.')
    # metin oyunun kendisinden değil, araçla açılmış bir kopyadan okunuyorsa
    a['kaynak'] = a.get('kaynak_klasoru') or a['oyun_klasoru']
    if not os.path.isdir(a['kaynak']):
        sys.exit('kaynak_klasoru bulunamadi: %r' % a['kaynak'])
    return a


def ozet(yol):
    h = hashlib.sha256()
    with open(yol, 'rb') as f:
        while b := f.read(1 << 20):
            h.update(b)
    return h.hexdigest()


def kod_deseni(ayar):
    ek = MOTOR_KOD.get(ayar.get('motor', '').split('-')[0], [])
    return re.compile('|'.join('(?:%s)' % k for k in list(ayar.get('kodlar', [])) + ek + KOD))


def kucuk(s):
    return s.replace('I', 'ı').replace('İ', 'i').lower()


def hata(en, tr, desen):
    """Oyunu bozabilecek hata varsa açıklamasını, yoksa None döndürür."""
    if not isinstance(tr, str) or (en.strip() and not tr.strip()):
        return 'boş çeviri'
    a, b = (collections.Counter(m.group(0) for m in desen.finditer(s)) for s in (en, tr))
    if a != b:
        return 'kodlar farklı: eksik %s, fazla %s' % (list((a - b).elements()), list((b - a).elements()))
    if '\u0307' in tr:
        return 'bozuk i harfi (birleşen nokta U+0307)'
    if '\ufffd' in tr or re.search('Ã[§¶¼‡–œ]|Ä[ŸžŸ±°]|Å[Ÿž]', tr):
        return 'karakter kodlaması bozulmuş'
    kotu = sorted({c for c in tr if c.isalpha() and c not in HARF and c not in en})
    if kotu:
        return 'Türkçede olmayan harf: %s' % ' '.join(kotu)
    return None


def ceviri_bul(ceviri, kaynak):
    """Satıra özel çeviri yoksa aynı türdeki aynı metnin çevirisini kullanan arama fonksiyonu."""
    ortak = {}
    for x in kaynak:
        c = ceviri.get(x['id'])
        if c and c['en'] == x['en']:
            ortak.setdefault((x['tur'], x['en']), c['tr'])

    def bul(x):
        c = ceviri.get(x['id'])
        return c['tr'] if c and c['en'] == x['en'] else ortak.get((x['tur'], x['en']))
    return bul
