"""Oyunun motorunu ve engelleri bulur. Yalnızca okur.

  motor.py                  Steam'de kurulu oyunları listeler (Windows, Linux)
  motor.py <oyun klasörü>   motoru, hile korumasını, metin ve font adaylarını yazar
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ortak  # noqa: F401  (çıktı kodlaması)

HILE = ('easyanticheat', 'battleye', 'beclient', 'beservice', 'vgk.sys', 'gameguard', 'xigncode', 'equ8', 'anticheatexpert')
METIN = ('.json', '.csv', '.tsv', '.txt', '.xml', '.po', '.pot', '.mo', '.locres', '.srt', '.vtt', '.ass', '.ini', '.lua', '.yaml', '.yml', '.rpy', '.strings', '.resx')
DIL = re.compile(r'(?:^|[\\/_.\- ])(?:locali[sz]ation|lang(?:uage)?s?|i18n|l10n|subtitles?|dialog(?:ue)?s?|strings?|texts?|english|en|en[-_]us)(?:[\\/_.\- ]|$)', re.I)


def steam():
    K = []
    if os.name == 'nt':
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r'Software\Valve\Steam') as k:
                K.append(winreg.QueryValueEx(k, 'SteamPath')[0])
        except OSError:
            pass
    K += [os.path.expanduser(p) for p in ('~/.steam/steam', '~/.local/share/Steam')]
    gor = {}
    for k in K:
        v = os.path.join(k, 'steamapps', 'libraryfolders.vdf')
        if not os.path.exists(v):
            continue
        for p in re.findall(r'"path"\s+"([^"]+)"', open(v, encoding='utf-8', errors='replace').read()):
            d = os.path.join(p.replace('\\\\', '\\'), 'steamapps')
            for f in os.listdir(d) if os.path.isdir(d) else []:
                if f.startswith('appmanifest_'):
                    s = open(os.path.join(d, f), encoding='utf-8', errors='replace').read()
                    ad, kl = (re.search(r'"%s"\s+"([^"]+)"' % a, s) for a in ('name', 'installdir'))
                    y = kl and os.path.join(d, 'common', kl[1])
                    if ad and y and os.path.isdir(y):
                        gor[os.path.realpath(y)] = ad[1]
    return sorted((a, y) for y, a in gor.items())


def tara(kok, sinir=200000):
    L = []
    for d, _, F in os.walk(kok):
        for f in F:
            y = os.path.join(d, f)
            try:
                L.append((os.path.relpath(y, kok).replace('\\', '/'), os.path.getsize(y)))
            except OSError:
                continue
            if len(L) >= sinir:
                return L
    return L


def imza(kok, ad, baytlar):
    try:
        with open(os.path.join(kok, ad), 'rb') as f:
            return f.read(len(baytlar)) == baytlar
    except OSError:
        return False


def bul(kok):
    L = tara(kok)
    ad = [a for a, _ in L]
    k = [a.lower() for a in ad]
    var = lambda d: any(re.search(d, a) for a in k)
    ilk = lambda d: next((ad[i] for i, a in enumerate(k) if re.search(d, a)), '')
    motor, kanit, not_ = 'bilinmiyor', '', []
    if var(r'(^|/)renpy/') or var(r'\.rpyc?$') or var(r'\.rpa$'):
        motor, kanit = 'renpy', ilk(r'\.(rpyc?|rpa)$') or ilk(r'(^|/)renpy/')
        if var(r'\.rpa$'):
            not_.append('Betikler .rpa arşivinde olabilir.')
    elif var(r'(^|/)js/rpg_core\.js$') or var(r'(^|/)js/rmmz_core\.js$'):
        motor, kanit = 'rpgmaker-mv-mz', ilk(r'js/(rpg_core|rmmz_core)\.js$')
    elif var(r'\.(rgss3a|rgss2a|rgssad)$') or var(r'\.(rvdata2?|rxdata)$'):
        motor, kanit = 'rpgmaker-xp-vx-ace', ilk(r'\.(rgss3a|rgss2a|rgssad|rvdata2?|rxdata)$')
    elif var(r'_data/globalgamemanagers$') or var(r'(^|/)unityplayer\.dll$') or var(r'_data/data\.unity3d$'):
        il2 = var(r'(^|/)gameassembly\.(dll|so)$')
        motor, kanit = 'unity-il2cpp' if il2 else 'unity-mono', ilk(r'globalgamemanagers$|unityplayer\.dll$|data\.unity3d$')
    elif var(r'/content/paks/.*\.(pak|utoc)$') or var(r'engine/binaries/'):
        motor, kanit = 'unreal', ilk(r'content/paks/') or ilk(r'engine/binaries/')
        if var(r'\.utoc$'):
            not_.append('IoStore (.utoc/.ucas) var. .locres genellikle .pak içindedir, önce oraya bak.')
    elif any(imza(kok, a, b'GDPC') for a in ad if a.lower().endswith('.pck')):   # Wwise ses paketleri de .pck uzantılıdır
        motor, kanit = 'godot', ilk(r'\.pck$')
    elif var(r'\.forge$'):
        motor, kanit = 'anvil', ilk(r'\.forge$')
    elif var(r'(^|/)data\.win$') or var(r'(^|/)game\.unx$'):
        motor, kanit = 'gamemaker', ilk(r'data\.win$|game\.unx$')
    elif var(r'\.vpk$') or var(r'(^|/)gameinfo\.txt$'):
        motor, kanit = 'source', ilk(r'gameinfo\.txt$|\.vpk$')
    hile = sorted({h for h in HILE for a in k if h in a})
    # tek dosyalık (Electron/Godot gibi) oyunlarda aday çıkmaması normaldir
    metin = sorted(((b, a) for a, b in L if a.lower().endswith(METIN) and DIL.search(a) and b > 200), reverse=True)[:25]
    font = [a for a in ad if a.lower().endswith(('.ttf', '.otf', '.ttc', '.woff', '.woff2', '.fnt'))][:20]
    tr = [a for a in ad if re.search(r'(^|[/_.\-])(tr|tr[-_]tr|turkish|turkce|türkçe)([/_.\-]|$)', a.lower())][:10]
    buyuk = sorted(L, key=lambda x: -x[1])[:8]
    return dict(oyun_klasoru=os.path.abspath(kok), motor=motor, kanit=kanit, hile_korumasi=hile, notlar=not_,
                dosya_sayisi=len(L), metin_adaylari=[a for _, a in metin], fontlar=font, turkce_izi=tr,
                en_buyuk=['%s (%d MB)' % (a, b >> 20) for a, b in buyuk])


if __name__ == '__main__':
    if len(sys.argv) < 2:
        for a, y in steam():
            print('%s\t%s' % (a, y))
    elif not os.path.isdir(sys.argv[1]):
        sys.exit('Klasor yok: ' + sys.argv[1])
    else:
        print(json.dumps(bul(sys.argv[1]), ensure_ascii=False, indent=1))
