"""AC Liberation Remastered .forge okuyucu (salt okunur)."""
import struct
MAG = bytes.fromhex('33aafb5799fa0410')

def lzo(s, n):
    """LZO1X açıcı"""
    o = bytearray(); i = 0; st = 0
    def uz(i, b):
        while s[i] == 0: b += 255; i += 1
        return i + 1, b + s[i]
    def kop(d, k):
        p = len(o) - d
        if p < 0: raise ValueError('lzo mesafe')
        if d >= k: o.extend(o[p:p + k])
        else:
            for j in range(k): o.append(o[p + j])
    if s[0] > 17:
        k = s[0] - 17; i = 1; o += s[i:i + k]; i += k; st = 4 if k >= 4 else k
    while True:
        t = s[i]; i += 1
        if t < 16:
            if st == 0:
                k = t + 3
                if t == 0: i, k = uz(i, 18)
                o += s[i:i + k]; i += k; st = 4; continue
            if st == 4: d = 2049 + (t >> 2) + (s[i] << 2); k = 3
            else: d = 1 + (t >> 2) + (s[i] << 2); k = 2
            i += 1; st = t & 3
        elif t >= 64:
            k = (t >> 5) + 1; d = 1 + ((t >> 2) & 7) + (s[i] << 3); i += 1; st = t & 3
        elif t >= 32:
            k = (t & 31) + 2
            if t & 31 == 0: i, k = uz(i, 33)
            v = s[i] | s[i + 1] << 8; i += 2; d = 1 + (v >> 2); st = v & 3
        else:
            k = (t & 7) + 2; h = (t & 8) << 11
            if t & 7 == 0: i, k = uz(i, 9)
            v = s[i] | s[i + 1] << 8; i += 2; d = h + (v >> 2) + 16384; st = v & 3
            if d == 16384: break
        kop(d, k)
        if st: o += s[i:i + st]; i += st
    if len(o) != n: raise ValueError('lzo boy %d != %d' % (len(o), n))
    return bytes(o)

class Forge:
    def __init__(s, p):
        s.f = open(p, 'rb'); s.f.seek(13); b = struct.unpack('<q', s.f.read(8))[0]
        s.f.seek(b); s.n = struct.unpack('<I', s.f.read(4))[0]
        s.f.seek(b + 0x20); s.f.read(4); t = struct.unpack('<q', s.f.read(8))[0]; s.L = []
        while t > 0:
            s.f.seek(t); n, _, it, nx, _, _, nt, _ = struct.unpack('<IIqqIIqq', s.f.read(48))
            s.f.seek(it); I = s.f.read(20 * n); s.f.seek(nt); N = s.f.read(192 * n)
            for i in range(n):
                o, k, z = struct.unpack_from('<qqI', I, 20 * i)
                s.L.append((N[192 * i + 44:192 * i + 172].split(b'\0')[0].decode('latin1'), o, k, z, struct.unpack_from('<I', N, 192 * i + 24 + 16)[0]))
            t = nx
    def ham(s, e): s.f.seek(e[1]); return s.f.read(e[3])

def bloklar(d):
    """[(başlangıç, son, açılmış veri)]"""
    o = []; p = d.find(MAG)
    while p >= 0:
        q = p + 8; ver, tip, a, b = struct.unpack_from('<HBHH', d, q); q += 7
        n = struct.unpack_from('<H', d, q)[0]; q += 2
        Z = [struct.unpack_from('<HH', d, q + 4 * i) for i in range(n)]; q += 4 * n; v = b''
        for u, c in Z:
            q += 4; x = d[q:q + c]; q += c; v += x if c == u else lzo(x, u)
        o.append((p, q, v, tip)); p = d.find(MAG, q)
    return o
