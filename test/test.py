"""python test/test.py   Uydurma küçük oyunlarla bütün akışı dener, gerçek oyuna dokunmaz."""
import importlib.util, random
import json, os, shutil, struct, subprocess, sys, tempfile, unittest, zlib

S = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'scripts')
sys.path.insert(0, S)
import bicimler, denetle, font, motor, ortak  # noqa: E402


def calis(betik, *a):
    r = subprocess.run([sys.executable, os.path.join(S, betik), *a], capture_output=True, encoding='utf-8')
    return r.returncode, r.stdout + r.stderr


def yaz(kok, ad, veri):
    y = os.path.join(kok, ad)
    os.makedirs(os.path.dirname(y), exist_ok=True)
    if not isinstance(veri, (bytes, str)):
        veri = json.dumps(veri, ensure_ascii=False, separators=(',', ':'))
    with open(y, 'wb') as f:
        f.write(veri.encode() if isinstance(veri, str) else veri)


def oku(kok, ad):
    with open(os.path.join(kok, ad), 'rb') as f:
        return f.read()


K = lambda k, *p: dict(code=k, indent=0, parameters=list(p))
HARITA = dict(displayName='Old Town', note='<Speed: 5>', events=[None, dict(id=1, name='EV001', note='do not touch', pages=[dict(list=[
    K(101, 'Actor1', 0, 0, 2, 'Mira'), K(401, 'Hello \\N[1], you have'), K(401, '%d coins left.'.replace('%d', '\\V[3]')),
    K(102, ['Open the door', 'Leave'], 1), K(402, 0, 'Open the door'), K(356, 'PluginCommand hello world'),
    K(401, 'Hello again.'), K(0)])])])
ESYA = [None, dict(id=1, name='Potion', description='Restores %1 HP.', note='<tag: Potion>')]

RENPY = '''# TODO: Translation updated at 2026-01-01 10:00

# game/script.rpy:10
translate turkish start_1a2b3c4d:

    # e happy "Hi [player], {b}wait{/b} for \\"me\\"!"
    e happy ""

# game/script.rpy:12
translate turkish start_5e6f7a8b:

    # voice "v/01.ogg"
    # "Eileen" "Two strings."
    # "Narration line."
    voice "v/01.ogg"
    "Eileen" ""
    "Narration line."

translate turkish strings:

    # game/script.rpy:20
    old "Go West"
    new ""

translate turkish python:
    gui.text_font = "a.ttf"
'''


class Bicimler(unittest.TestCase):
    def dene(self, bicim, ham, ceviri, ayar=None, ad='x'):
        """Değişiklik yokken bayt bayt aynı kalmalı; çeviri yazılınca aynen geri okunmalı."""
        isle, L = bicimler.BICIM[bicim], []
        self.assertEqual(isle(ham, lambda k, en, s, t, kim='': L.append((en, t, kim)) or s, ad, ayar or {}), ham)
        yeni = isle(ham, lambda k, en, s, t, kim='': ceviri.get(en, s), ad, ayar or {})
        G = []
        isle(yeni, lambda k, en, s, t, kim='': G.append(s) or s, ad, ayar or {})
        self.assertEqual(G, [ceviri.get(e, e) for e, _, _ in L])
        return L, yeni

    def test_renpy(self):
        c = {'Hi [player], {b}wait{/b} for "me"!': 'Selam [player], {b}bekle{/b} "beni"!', 'Two strings.': 'İki dizgi.',
             'Narration line.': 'Anlatım.', 'Go West': 'Batıya git'}
        for r in (RENPY, RENPY.replace('\n', '\r\n')):
            L, yeni = self.dene('renpy', r.encode(), c)
            y = yeni.decode()
            self.assertEqual([(e, k) for e, _, k in L], [(list(c)[0], 'e happy'), ('Two strings.', 'Eileen'), ('Narration line.', ''), ('Go West', '')])
            self.assertIn('e happy "Selam [player], {b}bekle{/b} \\"beni\\"!"', y)
            self.assertIn('"Eileen" "İki dizgi."', y)
            self.assertIn('old "Go West"', y)
            self.assertIn('voice "v/01.ogg"', y)
            self.assertIn('gui.text_font = "a.ttf"', y)

    def test_rpgmaker(self):
        c = {'Hello \\N[1], you have\n\\V[3] coins left.': 'Merhaba \\N[1],\nkesende\n\\V[3] altın kaldı.', 'Mira': 'Mira Hanım', 'Leave': 'Çık'}
        L, yeni = self.dene('rpgmaker', json.dumps(HARITA, separators=(',', ':')).encode(), c, ad='data/Map001.json')
        v = json.loads(yeni)
        self.assertEqual(v['events'][1]['note'], 'do not touch')
        kod = [x['code'] for x in v['events'][1]['pages'][0]['list']]
        self.assertEqual(kod, [101, 401, 401, 401, 102, 402, 356, 401, 0])   # üç satıra çıktı
        self.assertIn(('Hello again.', 'diyalog', 'Mira'), L)
        L, _ = self.dene('rpgmaker', json.dumps(ESYA).encode(), {'Potion': 'İksir'}, ad='data/Items.json')
        self.assertEqual([e for e, _, _ in L], ['Potion', 'Restores %1 HP.'])

    def test_json_bicimi_korur(self):
        for h in ('{\n  "a": "One",\n  "b": ["Two", 3]\n}\n', '{\r\n\t"a": "One"\r\n}', '{"a":"One"}'):
            _, y = self.dene('json', h.encode(), {'One': 'Bir ğ'})
            self.assertEqual(json.loads(y), json.loads(h.replace('One', 'Bir ğ')))   # satır düzeni değişebilir, içerik değişmez
            self.assertEqual((b'\r\n' in y, y.endswith(b'\n')), ('\r\n' in h, h.endswith('\n')))
        _, y = self.dene('json', b'\xef\xbb\xbf{"a":"One"}', {'One': 'Şu'})
        self.assertTrue(y.startswith(b'\xef\xbb\xbf'))

    def test_csv_altyazi_xunity(self):
        a = {'csv': dict(kaynak='source', hedef='target', anahtar='key')}
        h = b'key,source,target\nk1,"Hello, you",\nk2,Bye,\n'
        y = bicimler.csv_isle(h, lambda k, en, s, t, kim='': {'Hello, you': 'Selam, sen', 'Bye': 'Hoşça kal'}[en], 'x.csv', a)
        self.assertEqual(y.decode(), 'key,source,target\nk1,"Hello, you","Selam, sen"\nk2,Bye,Hoşça kal\n')
        srt = b'1\r\n00:00:01,000 --> 00:00:02,000\r\nHello\r\nthere\r\n\r\n2\r\n00:00:03,000 --> 00:00:04,000\r\nBye\r\n'
        _, y = self.dene('altyazi', srt, {'Hello\nthere': 'Merhaba', 'Bye': 'Güle güle'})
        self.assertIn('--> 00:00:02,000\r\nMerhaba\r\n\r\n2'.encode(), y)
        x = b'// not\nA\\=B=A\\=B\nHi\\nyou=Hi\\nyou\n'
        _, y = self.dene('xunity', x, {'A=B': 'Ç=D', 'Hi\nyou': 'Selam\nsana'})
        self.assertEqual(y.decode(), '// not\nA\\=B=Ç\\=D\nHi\\nyou=Selam\\nsana\n')


class Denetim(unittest.TestCase):
    def test_kodlar(self):
        d, r = ortak.kod_deseni({}), ortak.kod_deseni(dict(motor='renpy'))
        for en, tr in (('%s has %d', '%s, %d'), ('{0} of {name}', '{name}: {0}'), ('100% sure, 5% off', '%100 emin, %5 indirim'), ('Go <b>now</b>', '<b>Şimdi</b> git'),
                       ('\\C[2]Hi\\C[0]\\!', '\\C[2]Selam\\C[0]\\!'), ('[Sighs]', '[İç çeker]')):
            self.assertIsNone(ortak.hata(en, tr, d), (en, tr))
        self.assertIn('eksik', ortak.hata('Hi {name}', 'Selam', d))
        self.assertIn('eksik', ortak.hata('Hi [name]', 'Selam [isim]', r))
        self.assertIn('boş', ortak.hata('Hi', ' ', d))
        self.assertIn('nokta', ortak.hata('IT', 'i\u0307ş', d))
        self.assertIn('harf', ortak.hata('Hi', 'Sеlam', d))   # Kiril е
        self.assertIn('kodlama', ortak.hata('Hi', 'gÃ¼zel', d))

    def test_uyarilar(self):
        S = [('ui', 'Save', 'Oyunu şimdi buraya kaydet'), ('diyalog', 'Give it to {0}', "{0}'e ver"), ('diyalog', 'LOOK OUT NOW', 'Dikkat et'),
             ('diyalog', 'The lair is close', 'Mağara yakın'), ('diyalog', 'Where are you', 'Where are you'), ('ui', 'Open', 'Aç'), ('ad', 'Open', 'Açık')]
        kay = [dict(id=str(i), yer='', tur=t, en=e) for i, (t, e, _) in enumerate(S)]
        cev = {str(i): dict(en=e, tr=c) for i, (_, e, c) in enumerate(S)}
        H, U, _ = denetle.denetle(kay, cev, dict(sozluk={'lair': 'in'}))
        # 'in' yakın kelimesinde geçmediği için sözlük uyarısı çıkmalı
        self.assertFalse(H)
        for u in ('arayüz için uzun', 'değişkene ek yapıştırılmış', 'BÜYÜK HARF korunmamış', 'sözlüğe uymuyor: lair', 'aslıyla aynı', 'aynı metin farklı çevrilmiş'):
            self.assertIn(u, U)

    def test_font(self):
        def ttf(harf, woff=False):
            k = sorted(map(ord, harf)) + [0xFFFF]
            n = len(k)
            c = struct.pack('>HHHHHHH', 4, 16 + 8 * n, 0, n * 2, 0, 0, 0) + struct.pack('>%dH' % n, *k) + b'\0\0' + struct.pack('>%dH' % n, *k)
            c += struct.pack('>%dH' % n, *[(i + 1 - x) & 0xFFFF for i, x in enumerate(k[:-1])], 1) + bytes(2 * n)
            c = struct.pack('>HHHHI', 0, 1, 3, 1, 12) + c
            if woff:
                z = zlib.compress(c)
                return b'wOFF' + bytes(8) + struct.pack('>H', 1) + bytes(30) + struct.pack('>4sIIII', b'cmap', 64, len(z), len(c), 0) + z
            return b'\0\1\0\0' + struct.pack('>H', 1) + bytes(6) + struct.pack('>4sIII', b'cmap', 0, 28, len(c)) + c
        with tempfile.TemporaryDirectory() as d:
            yaz(d, 'tam.ttf', ttf(ortak.TURKCE)); yaz(d, 'tam.woff', ttf(ortak.TURKCE, True)); yaz(d, 'eksik.ttf', ttf('abcçöüÇÖÜ'))
            self.assertEqual(calis('font.py', d + '/tam.ttf', d + '/tam.woff')[0], 0)
            k, c = calis('font.py', d + '/eksik.ttf')
            self.assertEqual((k, c.strip().split(': ')[-1]), (1, 'Ğ ğ İ ı Ş ş'))

    def test_motor_godot(self):
        with tempfile.TemporaryDirectory() as d:
            yaz(d, 'oyun.pck', b'GDPC\x01'); yaz(d, 'ses.pck', b'AKPK')
            self.assertEqual(motor.bul(d)['motor'], 'godot')

    def test_motor(self):
        for f, m in (('game/script.rpyc', 'renpy'), ('js/rmmz_core.js', 'rpgmaker-mv-mz'), ('X_Data/globalgamemanagers', 'unity-mono'),
                     ('X/Content/Paks/X-Windows.pak', 'unreal'), ('data.win', 'gamemaker'), ('art.rcf', 'bilinmiyor'), ('ses.pck', 'bilinmiyor'), ('DataPC.forge', 'anvil')):
            with tempfile.TemporaryDirectory() as d:
                yaz(d, f, 'x'); yaz(d, 'EasyAntiCheat/a.dll', 'x')
                b = motor.bul(d)
                self.assertEqual((b['motor'], b['hile_korumasi']), (m, ['easyanticheat']))


class AcLiberation(unittest.TestCase):
    def test_paket_yazip_okur(self):
        d = os.path.join(os.path.dirname(S), 'ornekler', 'ac-liberation-remastered')
        yol = importlib.util.spec_from_file_location('acl_cozucu', os.path.join(d, 'cozucu.py'))
        c = importlib.util.module_from_spec(yol)
        yol.loader.exec_module(c)
        v = bytes(8) + struct.pack('<I', 2) + b'ab' + bytes(9) + c.IZ + bytes(4)
        B = [[1000, [(1000 + 3 * i, 'Işığı söndür, şu %d numaralı ğĞİ kapıyı aç! ' % (i % 50) * (i % 4 + 1)) for i in range(900)]],
             [90007, [(90007, 'Çık'), (90009, 'Çık')]]]
        self.assertEqual(c.coz(c.yaz(v, B)), B)
        r = random.Random(1)   # 65 KB sınırını aşınca bölüm bölünür, kimlikler korunur
        uzun = [(i, ''.join(r.choice('abcdefghijklmnopqrstuvwxyz') for _ in range(700))) for i in range(300)]
        z = c.coz(c.yaz(v, [[0, uzun]]))
        self.assertGreater(len(z), 1)
        self.assertEqual([x for _, L in z for x in L], uzun)


class Akis(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.oyun, self.is_ = os.path.join(self.d, 'oyun'), os.path.join(self.d, 'is')
        yaz(self.oyun, 'data/Map001.json', HARITA)
        yaz(self.oyun, 'data/Items.json', ESYA)
        yaz(self.oyun, 'game.exe', b'\0' * 100)
        yaz(self.is_, 'ayar.json', dict(oyun_klasoru=self.oyun, motor='rpgmaker', dosyalar=[dict(desen='data/*.json', bicim='rpgmaker')]))
        self.once = self.foto()

    def tearDown(self):
        shutil.rmtree(self.d)

    def foto(self):
        return {os.path.relpath(os.path.join(a, f), self.oyun): oku(a, f) for a, _, F in os.walk(self.oyun) for f in F}

    def tamam(self, *a):
        k, c = calis(a[0], *a[1:])
        self.assertEqual(k, 0, c)
        return c

    def cevir(self, bozuk=False):
        self.tamam('parti.py', 'hazirla', self.is_)
        p = json.loads(oku(self.is_, 'parti/001.json'))
        sozluk = {'Potion': 'İksir', 'Open the door': 'Kapıyı aç', 'Leave': 'Çık', 'Mira': 'Mira', 'Old Town': 'Eski Şehir', 'Hello again.': 'Yine merhaba.'}
        c = {x['id']: sozluk.get(x['en'], x['en'].replace('Hello', 'Merhaba').replace('you have', 'sende').replace('coins left', 'altın kaldı')
                                 .replace('Restores', 'İyileştirir:')) for x in p}
        if bozuk:
            c[next(x['id'] for x in p if '%1' in x['en'])] = 'Can doldurur.'
        yaz(self.is_, 'parti/001.tr.json', c)
        return self.tamam('parti.py', 'al', self.is_)

    def test_bastan_sona(self):
        self.tamam('metin.py', 'cikar', self.is_)
        self.assertEqual(self.foto(), self.once)
        self.assertEqual(calis('denetle.py', self.is_)[0], 1)          # henüz çeviri yok
        self.assertIn('red 1', self.cevir(bozuk=True))
        self.tamam('parti.py', 'hazirla', self.is_)
        p = json.loads(oku(self.is_, 'parti/001.json'))
        self.assertEqual(len(p), 1)
        self.assertIn('%1', p[0]['hata'])
        self.assertIn('red 0', self.cevir())
        self.tamam('denetle.py', self.is_)
        self.assertIn('cevirisi olmayan 0', self.tamam('metin.py', 'uygula', self.is_))
        self.assertEqual(self.foto(), self.once)                        # hâlâ oyuna dokunulmadı
        yaz(self.is_, 'ek/fonts/tr.ttf', b'font')
        self.tamam('yama.py', 'kur', self.is_)
        s = self.foto()
        self.assertIn('Eski Şehir'.encode(), s[os.path.join('data', 'Map001.json')])
        self.assertEqual(s['game.exe'], self.once['game.exe'])
        self.tamam('metin.py', 'uygula', self.is_)
        self.tamam('yama.py', 'kur', self.is_)                          # üstüne yeniden kurmak yedeği bozmamalı
        self.tamam('yama.py', 'geri', self.is_)
        self.assertEqual(self.foto(), self.once)

    def test_kontrol(self):
        with tempfile.TemporaryDirectory() as d:
            k = [dict(id='i%d' % i, en='Text %d' % (i // 2), tur='ui', yer='a|%d' % i, kim='') for i in range(200)]
            yaz(d, 'kaynak.json', k)
            yaz(d, 'ceviri.json', {x['id']: dict(en=x['en'], tr='Metin ' + x['en'][5:]) for x in k[1::2] if x['id'] != 'i199'})
            self.tamam('parti.py', 'kontrol', d, '--adet', '3', '--satir', '10')
            P = [json.loads(oku(d, 'kontrol/%03d.json' % n)) for n in (1, 2, 3)]
            self.assertEqual([len(p) for p in P], [10, 10, 9])              # baş, orta, son; çevrilmemiş satır yok
            self.assertEqual((P[0][0]['id'], P[0][0]['tr']), ('i1', 'Metin 0'))   # çevirinin sahibi olan satır
            self.assertEqual(P[2][-1]['en'], 'Text 98')

    def test_ayri_kaynak(self):
        """Metin kopyadan okunur; oyuna yalnızca ek klasörü kurulur."""
        kopya = os.path.join(self.d, 'kopya')
        yaz(kopya, 'game/tl/turkish/script.rpy', RENPY)
        yaz(self.is_, 'ayar.json', dict(oyun_klasoru=self.oyun, kaynak_klasoru=kopya, motor='renpy',
                                        dosyalar=[dict(desen='game/tl/turkish/**/*.rpy', bicim='renpy')]))
        self.tamam('metin.py', 'cikar', self.is_)
        k = json.loads(oku(self.is_, 'kaynak.json'))
        yaz(self.is_, 'ceviri.json', {x['id']: dict(en=x['en'], tr=x['en'] + ' ş') for x in k})
        self.tamam('metin.py', 'uygula', self.is_)
        self.assertEqual(calis('yama.py', 'kur', self.is_)[0], 1)
        shutil.copytree(os.path.join(self.is_, 'cikti'), os.path.join(self.is_, 'ek'))
        self.tamam('yama.py', 'kur', self.is_)
        self.assertIn('new "Go West ş"'.encode(), oku(self.oyun, 'game/tl/turkish/script.rpy'))
        self.tamam('yama.py', 'geri', self.is_)
        self.assertEqual(self.foto(), self.once)

    def test_guncellenen_oyuna_dokunmaz(self):
        self.tamam('metin.py', 'cikar', self.is_)
        self.cevir()
        self.tamam('metin.py', 'uygula', self.is_)
        yaz(self.oyun, 'data/Items.json', ESYA + [None])
        f = self.foto()
        k, c = calis('yama.py', 'kur', self.is_)
        self.assertEqual((k, self.foto() == f), (1, True), c)
        yaz(self.oyun, 'data/Items.json', ESYA)
        self.tamam('yama.py', 'kur', self.is_)
        yaz(self.oyun, 'data/Items.json', ESYA + [None])
        f = self.foto()
        k, c = calis('yama.py', 'geri', self.is_)
        self.assertEqual((k, self.foto() == f), (1, True), c)

    @unittest.skipUnless(os.name == 'nt', 'dosya kilidi Windows davranışıdır')
    def test_oyun_acikken_kurulum_geri_alinir(self):
        self.tamam('metin.py', 'cikar', self.is_)
        self.cevir()
        self.tamam('metin.py', 'uygula', self.is_)
        with open(os.path.join(self.oyun, 'data/Map001.json'), 'rb'):
            k, c = calis('yama.py', 'kur', self.is_)
        self.assertEqual(k, 1, c)
        self.assertEqual(self.foto(), self.once)

    def test_bozuk_bicim_durdurur(self):
        yaz(self.is_, 'kotu.py', 'def isle(ham, fn, ad, ayar):\n    fn("a", "Hello", "Hello", "ui")\n    return ham + b" "\n')
        yaz(self.is_, 'ayar.json', dict(oyun_klasoru=self.oyun, dosyalar=[dict(desen='data/*.json', bicim='ozel:kotu.py')]))
        k, c = calis('metin.py', 'cikar', self.is_)
        self.assertEqual(k, 1)
        self.assertIn('GIDIS-DONUS', c)

    def test_calisma_klasoru_oyunun_icinde_olamaz(self):
        yaz(self.oyun, 'is/ayar.json', dict(oyun_klasoru=self.oyun))
        self.assertEqual(calis('metin.py', 'cikar', os.path.join(self.oyun, 'is'))[0], 1)


if __name__ == '__main__':
    unittest.main()
