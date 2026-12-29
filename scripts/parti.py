"""Çeviriyi küçük partilere böler, gelen cevapları denetleyip kabul eder. Yarıda kalırsa kaldığı yerden sürer.

  parti.py hazirla <is> [--adet N] [--satir 80] [--ara desen]   <is>/parti/001.json ... yazar
  parti.py al      <is>                                         <is>/parti/001.tr.json ... okur
  parti.py kontrol <is> [--adet N] [--satir 80]                 çevrilenlerden oyuna yayılmış N bölümü aslıyla <is>/kontrol/ altına yazar

Cevap dosyası yalnızca {"id": "Türkçe metin"} içerir. Reddedilen satır, sonraki hazirla'da "hata" alanıyla geri gelir.
"""
import argparse, glob, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ortak import ayar_oku, ceviri_bul, hata, kod_deseni, oku, yaz


def hazirla(is_, adet, satir, ara):
    P = os.path.join(is_, 'parti')
    if glob.glob(os.path.join(P, '*.tr.json')):
        sys.exit('Alinmamis cevap var. Once: parti.py al')
    for f in glob.glob(os.path.join(P, '*.json')):
        os.remove(f)
    kaynak = oku(os.path.join(is_, 'kaynak.json'))
    bul = ceviri_bul(oku(os.path.join(is_, 'ceviri.json'), {}), kaynak)
    red = oku(os.path.join(is_, 'red.json'), {})
    gorulen, bekleyen = set(), []
    for x in kaynak:
        k = (x['tur'], x['en'])
        if k in gorulen or bul(x) is not None or (ara and not re.search(ara, x['yer'] + '\n' + x['en'], re.I)):
            continue
        gorulen.add(k)
        bekleyen.append(dict(x, hata=red[x['id']]) if x['id'] in red else x)
    L, boy = [], 0
    for x in bekleyen:
        b = len(x['en']) + len(x['yer']) + 60
        if not L or len(L[-1]) >= satir or boy + b > 16000:
            L.append([])
            boy = 0
        L[-1].append(x)
        boy += b
    verilen = L[:adet] if adet else L
    for n, p in enumerate(verilen, 1):
        yaz(os.path.join(P, '%03d.json' % n), p)
    print('bekleyen metin %d, toplam parti %d, yazilan parti %d' % (len(bekleyen), len(L), len(verilen)))


def kontrol(is_, adet, satir):
    K = os.path.join(is_, 'kontrol')
    kaynak, ceviri = oku(os.path.join(is_, 'kaynak.json')), oku(os.path.join(is_, 'ceviri.json'), {})
    bul, tek = ceviri_bul(ceviri, kaynak), {}
    for x in kaynak:
        tr = bul(x)
        if tr is not None:
            k = (x['tur'], x['en'], tr)
            # düzeltme ortak çeviriyi değiştirsin diye, çevirinin asıl sahibi olan satır seçilir
            if k not in tek or (tek[k]['id'] not in ceviri and x['id'] in ceviri):
                tek[k] = dict(x, tr=tr)
    S = list(tek.values())
    L = [S[i:i + satir] for i in range(0, len(S), satir)]
    if adet and len(L) > adet:
        L = [L[i * (len(L) - 1) // max(adet - 1, 1)] for i in range(adet)]
    for f in glob.glob(os.path.join(K, '*.json')):
        os.remove(f)
    for n, p in enumerate(L, 1):
        yaz(os.path.join(K, '%03d.json' % n), p)
    print('cevrilmis tekrarsiz metin %d, kontrol icin yazilan %d satir, %d dosya' % (len(S), sum(map(len, L)), len(L)))


def al(is_):
    desen = kod_deseni(ayar_oku(is_))
    ara = {x['id']: x for x in oku(os.path.join(is_, 'kaynak.json'))}
    cy, ry = os.path.join(is_, 'ceviri.json'), os.path.join(is_, 'red.json')
    ceviri, red = oku(cy, {}), oku(ry, {})
    kabul, geri, bozuk = 0, [], []
    for f in sorted(glob.glob(os.path.join(is_, 'parti', '*.tr.json'))):
        try:
            c = oku(f)
            assert isinstance(c, dict)
        except (ValueError, AssertionError) as e:
            bozuk.append('%s: gecerli bir JSON nesnesi degil (%s)' % (os.path.basename(f), e))
            continue
        for i, tr in c.items():
            if i not in ara:
                geri.append((i, 'bilinmeyen id', ''))
                continue
            h = hata(ara[i]['en'], tr, desen)
            if h:
                red[i] = h
                geri.append((i, h, ara[i]['en']))
            else:
                ceviri[i] = dict(en=ara[i]['en'], tr=tr)
                red.pop(i, None)
                kabul += 1
        yaz(cy, ceviri)
        yaz(ry, red)
        os.remove(f)
    print('kabul %d, red %d' % (kabul, len(geri)))
    for i, h, en in geri[:20]:
        print('  %s  %s  | %s' % (i, h, en[:90].replace('\n', ' / ')))
    if bozuk:
        sys.exit('\n'.join(bozuk))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('is_ne', choices=['hazirla', 'al', 'kontrol'])
    ap.add_argument('klasor')
    ap.add_argument('--adet', type=int, default=0)
    ap.add_argument('--satir', type=int, default=80)
    ap.add_argument('--ara', default='')
    a = ap.parse_args()
    if a.is_ne == 'hazirla':
        hazirla(a.klasor, a.adet, a.satir, a.ara)
    elif a.is_ne == 'kontrol':
        kontrol(a.klasor, a.adet, a.satir)
    else:
        al(a.klasor)
