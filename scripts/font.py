"""Fontta Türkçe harf var mı bakar (TTF, OTF, TTC, WOFF). Yalnızca okur.

  font.py <font> [font...]              çğıöşüÇĞİÖŞÜ
  font.py --is <is> <font> [font...]    çeviride geçen bütün karakterler
"""
import os, struct, sys, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ortak import TURKCE, oku


def karakterler(yol):
    with open(yol, 'rb') as f:
        d = f.read()
    if d[:4] == b'wOF2':
        raise ValueError('WOFF2 okunamiyor, TTF surumune bak')
    if d[:4] == b'wOFF':
        for i in range(struct.unpack_from('>H', d, 12)[0]):
            t, o, s, u, _ = struct.unpack_from('>4sIIII', d, 44 + 20 * i)
            if t == b'cmap':
                c = d[o:o + s]
                return _cmap(zlib.decompress(c) if s < u else c)
        raise ValueError('cmap tablosu yok')
    b = struct.unpack_from('>I', d, 12)[0] if d[:4] == b'ttcf' else 0
    if d[b:b + 4] not in (b'\0\1\0\0', b'OTTO', b'true'):
        raise ValueError('taninmayan font bicimi')
    for i in range(struct.unpack_from('>H', d, b + 4)[0]):
        t, _, o, s = struct.unpack_from('>4sIII', d, b + 12 + 16 * i)
        if t == b'cmap':
            return _cmap(d[o:o + s])
    raise ValueError('cmap tablosu yok')


def _cmap(c):
    K = set()
    for i in range(struct.unpack_from('>H', c, 2)[0]):
        p, e, o = struct.unpack_from('>HHI', c, 4 + 8 * i)
        if not (p == 0 or (p == 3 and e in (1, 10))):
            continue
        b = struct.unpack_from('>H', c, o)[0]
        if b == 4:
            n = struct.unpack_from('>H', c, o + 6)[0] // 2
            son = struct.unpack_from('>%dH' % n, c, o + 14)
            bas = struct.unpack_from('>%dH' % n, c, o + 16 + 2 * n)
            dlt = struct.unpack_from('>%dH' % n, c, o + 16 + 4 * n)
            r = o + 16 + 6 * n
            ofs = struct.unpack_from('>%dH' % n, c, r)
            for j in range(n):
                for k in range(bas[j], son[j] + 1):
                    if k == 0xFFFF:
                        continue
                    if ofs[j]:
                        q = r + 2 * j + ofs[j] + 2 * (k - bas[j])
                        g = struct.unpack_from('>H', c, q)[0] if q + 2 <= len(c) else 0
                        g = (g + dlt[j]) & 0xFFFF if g else 0
                    else:
                        g = (k + dlt[j]) & 0xFFFF
                    if g:
                        K.add(k)
        elif b == 12:
            for j in range(struct.unpack_from('>I', c, o + 12)[0]):
                x, y, _ = struct.unpack_from('>III', c, o + 16 + 12 * j)
                K.update(range(x, min(y, 0x10FFFF) + 1))
    return K


if __name__ == '__main__':
    A = sys.argv[1:]
    ist = set(TURKCE)
    if A[:1] == ['--is'] and len(A) > 2:
        ist |= {h for c in oku(os.path.join(A[1], 'ceviri.json')).values() for h in c['tr'] if not h.isspace()}
        A = A[2:]
    if not A:
        sys.exit(__doc__)
    kotu = 0
    for f in A:
        try:
            var = karakterler(f)
        except (ValueError, OSError, struct.error) as e:
            print('OKUNAMADI  %s: %s' % (f, e))
            kotu = 1
            continue
        yok = sorted(h for h in ist if ord(h) not in var)
        print('%s  %s%s' % ('EKSIK' if yok else 'TAMAM', f, ': ' + ' '.join(yok) if yok else ''))
        kotu |= bool(yok)
    sys.exit(kotu)
