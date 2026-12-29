"""Yamayı oyuna kurar, denetler, geri alır.

  yama.py kur   <is>   <is>/cikti ve <is>/ek içindekileri oyuna kopyalar (asıllar <is>/yedek'e)
                       ayar'da kaynak_klasoru varsa yalnızca <is>/ek kurulur
  yama.py durum <is>   her dosya: kurulu | orijinal | degismis
  yama.py geri  <is>   asılları birebir geri koyar, yamanın eklediği dosyaları siler

Tanımadığı bir dosyanın üstüne yazmaz: oyun güncellenmişse durur. Kurulum yarıda hata verirse kendini geri alır.
"""
import os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ortak import ayar_oku, oku, ozet, yaz


def _kopya(a, b):
    os.makedirs(os.path.dirname(b), exist_ok=True)
    shutil.copyfile(a, b + '.trtmp')
    try:
        os.replace(b + '.trtmp', b)
    except OSError:
        os.remove(b + '.trtmp')
        raise


def _yollar(is_):
    ayar = ayar_oku(is_)
    ky = os.path.join(is_, 'kurulum.json')
    return ayar['oyun_klasoru'], ky, oku(ky, {}), bool(ayar.get('kaynak_klasoru'))


def hal(oyun, ad, k):
    y = os.path.join(oyun, ad)
    s = ozet(y) if os.path.exists(y) else None
    return 'kurulu' if s == k['yeni'] else 'orijinal' if s == k['eski'] else 'degismis'


def kur(is_):
    oyun, ky, K, ayri = _yollar(is_)
    yeni = {}
    for kok in ('ek',) if ayri else ('cikti', 'ek'):
        for d, _, F in os.walk(os.path.join(is_, kok)):
            for f in F:
                y = os.path.join(d, f)
                yeni[os.path.relpath(y, os.path.join(is_, kok)).replace('\\', '/')] = y
    if not yeni:
        sys.exit('Kurulacak dosya yok. ' + ('Hazir dosyalari ek klasorune koy.' if ayri else 'Once: metin.py uygula'))
    artik = [a for a in K if a not in yeni]
    if artik:
        sys.exit('Onceki kurulumda olup simdi olmayan dosyalar var, once yama.py geri: ' + ', '.join(artik[:5]))
    for ad, k in K.items():
        if hal(oyun, ad, k) == 'degismis':
            sys.exit('%s kurulumdan sonra degismis (oyun guncellemesi?). Hicbir seye dokunulmadi.' % ad)
    for ad in yeni:
        org, y = os.path.join(is_, 'orijinal', ad), os.path.join(oyun, ad)
        if not ayri and ad not in K and os.path.exists(org) and (not os.path.exists(y) or ozet(y) != ozet(org)):
            sys.exit('%s metin cikarildiktan sonra degismis. Yeniden: metin.py cikar. Hicbir seye dokunulmadi.' % ad)
    # önce yedek ve kayıt, sonra oyun
    N = {}
    for ad, y in yeni.items():
        h, yd = os.path.join(oyun, ad), os.path.join(is_, 'yedek', ad)
        if ad in K:
            eski = K[ad]['eski']
        elif os.path.exists(h):
            _kopya(h, yd)
            eski = ozet(yd)
        else:
            eski = None
        N[ad] = dict(eski=eski, yeni=ozet(y))
    yaz(ky, N)
    try:
        for ad, y in yeni.items():
            _kopya(y, os.path.join(oyun, ad))
        kotu = [ad for ad in N if hal(oyun, ad, N[ad]) != 'kurulu']
        if kotu:
            raise OSError('yazilan dosya farkli: ' + kotu[0])
    except OSError as e:
        for ad, k in N.items():
            _asil(is_, oyun, ad, k)
        os.remove(ky)
        sys.exit('Kurulum olmadi, oyun eski haline donduruldu. Oyun acik olabilir. (%s)' % e)
    print('kurulan dosya %d, hepsi dogrulandi' % len(N))


def _asil(is_, oyun, ad, k):
    h = os.path.join(oyun, ad)
    if k['eski'] is None:
        if os.path.exists(h):
            os.remove(h)
    elif not os.path.exists(h) or ozet(h) != k['eski']:
        _kopya(os.path.join(is_, 'yedek', ad), h)


def geri(is_):
    oyun, ky, K, _ = _yollar(is_)
    if not K:
        sys.exit('Kurulu yama yok.')
    for ad, k in K.items():
        if hal(oyun, ad, k) == 'degismis':
            sys.exit('%s kurulumdan sonra degismis (oyun guncellemesi?). Hicbir seye dokunulmadi. '
                     'Magazadan dosya butunlugunu dogrulat.' % ad)
        if k['eski'] and ozet(os.path.join(is_, 'yedek', ad)) != k['eski']:
            sys.exit('%s yedegi bozuk. Hicbir seye dokunulmadi.' % ad)
    for ad, k in K.items():
        _asil(is_, oyun, ad, k)
    kotu = [ad for ad, k in K.items() if hal(oyun, ad, k) != 'orijinal']
    if kotu:
        sys.exit('Geri alinamayan: ' + ', '.join(kotu))
    os.remove(ky)
    print('geri alinan dosya %d, hepsi asliyla birebir ayni' % len(K))


def durum(is_):
    oyun, _, K, _ = _yollar(is_)
    if not K:
        print('kurulu yama yok')
    for ad, k in K.items():
        print(hal(oyun, ad, k), ad)


if __name__ == '__main__':
    if len(sys.argv) != 3 or sys.argv[1] not in ('kur', 'geri', 'durum'):
        sys.exit(__doc__)
    dict(kur=kur, geri=geri, durum=durum)[sys.argv[1]](sys.argv[2])
