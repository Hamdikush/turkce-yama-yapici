"""Metni oyundan çıkarır, çeviriyi yeni dosyalara yazar. Oyun klasörüne asla yazmaz.

  metin.py cikar  <is>   asılları <is>/orijinal'e kopyalar, <is>/kaynak.json üretir, gidiş-dönüş testi yapar
  metin.py uygula <is>   <is>/orijinal + ceviri.json -> <is>/cikti, sonra çıktıyı geri okuyup karşılaştırır
"""
import collections, glob, hashlib, json, os, re, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ortak import ayar_oku, ceviri_bul, oku, yaz, ozet
from bicimler import sec


def dosyalar(ayar):
    kok = os.path.realpath(ayar['kaynak'])
    gorulen = set()
    for d in ayar.get('dosyalar', []):
        bulunan = sorted(glob.glob(os.path.join(glob.escape(kok), d['desen']), recursive=True))
        if not bulunan:
            print('UYARI: desene uyan dosya yok:', d['desen'])
        for y in bulunan:
            y = os.path.realpath(y)
            if not os.path.isfile(y) or y in gorulen:
                continue
            if os.path.commonpath([kok, y]) != kok:
                sys.exit('Desen oyun klasorunun disina cikiyor: ' + y)
            gorulen.add(y)
            yield os.path.relpath(y, kok).replace('\\', '/'), d['bicim']


def gez(isle, ham, ad, ayar, karar):
    """karar(id, kayıt) -> yeni metin. Harf içermeyen metinler atlanır, olduğu gibi kalır."""
    sayac = collections.Counter()

    def fn(anahtar, en, simdiki, tur, kim=''):
        if not re.search(r'[^\W\d_]', en):
            return simdiki
        a = '%s|%s' % (ad, anahtar)
        sayac[a] += 1
        if sayac[a] > 1:
            a += '|%d' % sayac[a]
        i = hashlib.sha1(a.encode()).hexdigest()[:10]
        return karar(i, dict(id=i, yer=a, tur=tur, kim=kim, en=en, simdiki=simdiki))
    return isle(ham, fn, ad, ayar)


def cikar(is_):
    ayar = ayar_oku(is_)
    org = os.path.join(is_, 'orijinal')
    kurulu = {} if ayar.get('kaynak_klasoru') else oku(os.path.join(is_, 'kurulum.json'), {})
    kaynak, liste, birebir = [], [], 0
    for ad, bicim in dosyalar(ayar):
        hedef, oyun = os.path.join(org, ad), os.path.join(ayar['kaynak'], ad)
        if ad in kurulu:
            if ozet(oyun) != kurulu[ad]['yeni']:
                sys.exit('%s kurulumdan sonra degismis (oyun guncellemesi?). Once durumu incele.' % ad)
        else:
            os.makedirs(os.path.dirname(hedef), exist_ok=True)
            shutil.copyfile(oyun, hedef)
        isle = sec(bicim, is_)
        with open(hedef, 'rb') as f:
            ham = f.read()
        parca = []

        def topla(i, x):
            parca.append(x)
            return x['simdiki']
        try:
            geri = gez(isle, ham, ad, ayar, topla)
        except (UnicodeDecodeError, ValueError, KeyError, IndexError) as e:
            sys.exit('%s okunamadi (%s): %s: %s' % (ad, bicim, type(e).__name__, e))
        if geri != ham:
            sys.exit('GIDIS-DONUS TESTI KALDI: %s hic ceviri yokken bile degisiyor. Bicim uygun degil, devam etme.' % ad)
        birebir += 1
        # ikinci test: metin değişince yalnızca o metin değişiyor mu
        n = len(parca)
        isaret = gez(isle, ham, ad, ayar, lambda i, x: x['en'] + ' ĞŞİ')
        sonra = []
        gez(isle, isaret, ad, ayar, lambda i, x: sonra.append(x['simdiki']) or x['simdiki'])
        if sonra != [x['en'] + ' ĞŞİ' for x in parca]:
            sys.exit('YAZMA TESTI KALDI: %s icine yazilan metin ayni sekilde geri okunmuyor.' % ad)
        kaynak += [{k: v for k, v in x.items() if k != 'simdiki' and v != ''} for x in parca]
        liste.append(dict(ad=ad, bicim=bicim, metin=n))
    if not kaynak:
        sys.exit('Hic metin bulunamadi. Desenleri ve bicimi kontrol et.')
    yaz(os.path.join(is_, 'kaynak.json'), kaynak)
    yaz(os.path.join(is_, 'dosyalar.json'), liste)
    tek = {(x['tur'], x['en']) for x in kaynak}
    print('dosya %d, gidis-donus birebir %d' % (len(liste), birebir))
    print('metin %d, tekrarsiz %d, kelime %d' % (len(kaynak), len(tek), sum(len(e.split()) for _, e in tek)))
    print('turler', dict(collections.Counter(x['tur'] for x in kaynak)))


def uygula(is_):
    ayar = ayar_oku(is_)
    kaynak = oku(os.path.join(is_, 'kaynak.json'))
    ara = {x['id']: x for x in kaynak}
    bul = ceviri_bul(oku(os.path.join(is_, 'ceviri.json'), {}), kaynak)
    cikti = os.path.join(is_, 'cikti')
    yazilan = eksik = degisen = 0
    bozuk = []
    for d in oku(os.path.join(is_, 'dosyalar.json')):
        isle, ad = sec(d['bicim'], is_), d['ad']
        with open(os.path.join(is_, 'orijinal', ad), 'rb') as f:
            ham = f.read()
        beklenen = []

        def cevir(i, x):
            tr = bul(ara[i])
            beklenen.append(x['simdiki'] if tr is None else tr)
            return beklenen[-1]
        try:
            yeni = gez(isle, ham, ad, ayar, cevir)
        except UnicodeEncodeError as e:
            sys.exit('%s: bu dosyanin kodlamasi Turkce harfi tasimiyor: %s' % (ad, e))
        okunan = []
        gez(isle, yeni, ad, ayar, lambda i, x: okunan.append(x['simdiki']) or x['simdiki'])
        if okunan != beklenen:
            bozuk.append(ad)
        hedef = os.path.join(cikti, ad)
        if yeni == ham:
            if os.path.exists(hedef):
                os.remove(hedef)
        else:
            os.makedirs(os.path.dirname(hedef), exist_ok=True)
            with open(hedef, 'wb') as f:
                f.write(yeni)
            degisen += 1
    for x in kaynak:
        if bul(x) is None:
            eksik += 1
        else:
            yazilan += 1
    print('yazilan metin %d, cevirisi olmayan %d, degisen dosya %d' % (yazilan, eksik, degisen))
    if bozuk:
        sys.exit('GERI OKUMA KALDI: ' + ', '.join(bozuk))
    print('geri okuma: butun metinler beklenenle ayni')


if __name__ == '__main__':
    if len(sys.argv) != 3 or sys.argv[1] not in ('cikar', 'uygula'):
        sys.exit(__doc__)
    dict(cikar=cikar, uygula=uygula)[sys.argv[1]](sys.argv[2])
