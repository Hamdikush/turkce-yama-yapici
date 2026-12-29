"""Oyundaki İngilizce metin paketlerini kaynak/ klasörüne çıkarır. Oyuna yazmaz."""
import json, os
from forge import Forge, bloklar
from paketler import AD
W = os.path.dirname(os.path.abspath(__file__))
with open(W + '/ayar.json', encoding='utf-8-sig') as f:
    oyun = json.load(f)['oyun_klasoru'] + '/DataPC.forge'
if os.path.exists(W + '/yedek/DataPC.forge'):
    oyun = W + '/yedek/DataPC.forge'   # yama kuruluysa asıldan oku
F = Forge(oyun)
E = {e[0]: e for e in F.L}
os.makedirs(W + '/kaynak', exist_ok=True)
for ad, dosya in AD.items():
    with open(W + '/kaynak/' + dosya, 'wb') as f:
        f.write(bloklar(F.ham(E[ad]))[1][2])
    print(ad, '->', dosya)
