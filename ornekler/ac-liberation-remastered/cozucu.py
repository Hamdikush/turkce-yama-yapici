"""AC Liberation Remastered metin paketi (LocalizationPackage) için ozel: çözücü.
Metin, harf çifti tablosuyla sıkıştırılmıştır; tablo sayıları büyük uçludur. T[0] boştur, kod c -> T[c+1]."""
import collections, struct
IZ = bytes.fromhex('b58983d2'); ESIK = 250; SAYFA = ESIK + (255 - ESIK) * 256; UZUN = 24

def coz(v):
    """[[taban, [(id, metin)]]]"""
    a = v.index(IZ) + 8; esik, n = struct.unpack_from('>HH', v, a)
    T = [struct.unpack_from('>HH', v, a + 4 + 4 * i) for i in range(n)]; M = {}
    def ac(i):
        if i not in M:
            l, r = T[i]; M[i] = chr(l) if r == 0 else ac(r) + ac(l)
        return M[i]
    s = a + 4 + 4 * n; B = []
    for k in range(struct.unpack_from('>H', v, s)[0]):
        taban, veri, dizin = struct.unpack_from('>III', v, s + 2 + 12 * k); q = a + dizin
        m = struct.unpack_from('>H', v, q)[0]; X = struct.unpack_from('>%dH' % (2 * m + 1), v, q + 2); L = []; p = 0
        for j, e in zip((0,) + X[1::2], X[0::2]):
            c = v[a + veri + p:a + veri + e]; i = 0; o = []; p = e
            while i < len(c):
                x = c[i]; i += 1
                if x == 255: x = c[i] << 8 | c[i + 1]; i += 2
                elif x >= esik: x = esik + (x - esik) * 256 + c[i]; i += 1
                o.append(ac(x + 1))
            L.append((taban + j, ''.join(o)))
        B.append([taban, L])
    return B

def sikistir(S):
    """metinler -> (tablo, her metnin baytları)"""
    harf = sorted({c for s in S for c in s}); T = [(ord(c), None) for c in harf]; no = {c: i for i, c in enumerate(harf)}
    boy = [1] * len(T); D = [[no[c] for c in s] for s in S]
    for tur in range(60):
        C = collections.Counter(p for s in D for p in zip(s, s[1:])); sec = {}; kul = set()
        for (x, y), k in C.most_common(400):
            if k < 4 or len(sec) >= 80: break
            if x in kul or y in kul or boy[x] + boy[y] > UZUN: continue
            kul |= {x, y}; sec[x, y] = len(T); T.append((x, y)); boy.append(boy[x] + boy[y])
        if not sec: break
        for s in D:
            i = 0; o = []
            while i < len(s):
                y = sec.get((s[i], s[i + 1])) if i + 1 < len(s) else None
                if y is None: o.append(s[i]); i += 1
                else: o.append(y); i += 2
            s[:] = o
    C = collections.Counter(x for s in D for x in s)
    sira = sorted(range(len(T)), key=lambda i: -C[i]); yer = {i: j for j, i in enumerate(sira)}
    tablo = [(0, 0)] + [(T[i][0], 0) if T[i][1] is None else (yer[T[i][1]] + 1, yer[T[i][0]] + 1) for i in sira]
    def kod(c):
        if c < ESIK: return bytes([c])
        if c < SAYFA: return bytes([ESIK + (c - ESIK) // 256, (c - ESIK) % 256])
        return b'\xff' + struct.pack('>H', c)
    return tablo, [b''.join(kod(yer[x]) for x in s) for s in D]

def yaz(v, B):
    a = v.index(IZ) + 8; tablo, P = sikistir([s for _, L in B for _, s in L]); i = 0; G = []
    for taban, L in B:   # her bölümde konumlar 16 bittir: taşarsa bölümü böl
        g = [L[0][0], [], b'']
        for k, _ in L:
            if len(g[2]) + len(P[i]) > 65000: G.append(g); g = [k, [], b'']
            g[2] += P[i]; g[1].append((k - g[0], len(g[2]))); i += 1
        G.append(g)
    bas = struct.pack('>HH', ESIK, len(tablo)) + b''.join(struct.pack('>HH', *t) for t in tablo)
    p = len(bas) + 2 + 12 * len(G); tarif = struct.pack('>H', len(G)); diz = b''; Z = []
    for taban, K, _ in G:
        Z.append(p + len(diz)); diz += struct.pack('>HH', len(K) - 1, K[0][1]) + b''.join(struct.pack('>HH', k, e) for k, e in K[1:])
    q = p + len(diz)
    for (taban, K, veri), z in zip(G, Z): tarif += struct.pack('>III', taban, q, z); q += len(veri)
    govde = bas + tarif + diz + b''.join(g[2] for g in G); o = bytearray(v[:a] + govde)
    struct.pack_into('<I', o, a - 4, len(govde)); ad = struct.unpack_from('<I', o, 8)[0]
    struct.pack_into('<I', o, 4, len(o) - 13 - ad); return bytes(o)

def isle(ham, fn, ad, ayar):
    B = coz(ham); tur = 'diyalog' if 'altyazi' in ad else 'ui'
    Y = [[t, [(k, fn(str(k), s, s, tur, '')) for k, s in L]] for t, L in B]
    return ham if Y == B else yaz(ham, Y)
