"""cikti/*.pak -> ek/DataPC.forge. Oyunun arşivini kopyalar, yalnızca iki İngilizce metin paketini değiştirir, kalanın aynı olduğunu doğrular."""
import json, os, shutil, struct, sys, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from forge import Forge, MAG, bloklar
from paketler import AD
W = os.path.dirname(os.path.abspath(__file__))

def blok(d):
    P = [d[i:i + 32768] for i in range(0, len(d), 32768)]
    return (MAG + struct.pack('<HBHHH', 1, 0, 0x8000, 0x8000, len(P)) + b''.join(struct.pack('<HH', len(p), len(p)) for p in P)
            + b''.join(struct.pack('<I', zlib.adler32(p, 0)) + p for p in P))

def tablo(yol):
    """ad -> dizin satırının ve ad satırının dosyadaki yeri"""
    with open(yol, 'rb') as f:
        f.seek(13); b = struct.unpack('<q', f.read(8))[0]; f.seek(b + 0x24); t = struct.unpack('<q', f.read(8))[0]; f.seek(t)
        n, _, it, nx, _, _, nt, _ = struct.unpack('<IIqqIIqq', f.read(48)); assert nx == -1; f.seek(nt); N = f.read(192 * n)
        return {N[192 * i + 44:192 * i + 172].split(b'\0')[0].decode('latin1'): (it + 20 * i, nt + 192 * i) for i in range(n)}

oyun = json.load(open(W + '/ayar.json', encoding='utf-8-sig'))['oyun_klasoru'] + '/DataPC.forge'
if os.path.exists(W + '/yedek/DataPC.forge'): oyun = W + '/yedek/DataPC.forge'   # yama kuruluysa asıldan üret
hedef = W + '/ek/DataPC.forge'; os.makedirs(W + '/ek', exist_ok=True); shutil.copyfile(oyun, hedef)
A = Forge(oyun); E = {e[0]: e for e in A.L}; T = tablo(oyun); son = os.path.getsize(oyun); yeni = {}
with open(hedef, 'r+b') as f:
    for ad, dosya in AD.items():
        y = W + '/cikti/' + dosya
        if not os.path.exists(y): continue
        p = open(y, 'rb').read(); e = E[ad]; h = A.ham(e); B = bloklar(h); k = bytearray(B[0][2])
        assert struct.unpack_from('<I', k, 10)[0] == len(B[1][2]), 'boy alani beklenen yerde degil'
        struct.pack_into('<I', k, 10, len(p)); d = h[:B[0][0]] + blok(bytes(k)) + blok(p)
        i, n = T[ad]; f.seek(n); assert struct.unpack('<I', f.read(4))[0] == e[3]
        if len(d) <= e[3]: yer = e[1]
        else: yer = son; son += len(d)
        f.seek(yer); f.write(d); f.seek(i); f.write(struct.pack('<qqI', yer, e[2], len(d))); f.seek(n); f.write(struct.pack('<I', len(d))); yeni[ad] = p
        print(ad, 'eski', e[3], 'yeni', len(d), 'yerinde' if yer == e[1] else 'sona eklendi')
Y = Forge(hedef); ayni = 0
for a, b in zip(A.L, Y.L):
    if a[0] in yeni: assert bloklar(Y.ham(b))[1][2] == yeni[a[0]]
    else: assert a == b and A.ham(a) == Y.ham(b); ayni += 1
print('dogrulandi: degisen', len(yeni), 'aynen kalan', ayni, 'toplam', len(A.L))
