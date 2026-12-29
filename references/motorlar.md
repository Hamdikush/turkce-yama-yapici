# Motorlara göre yol

Yalnızca `motor.py` çıktısındaki motorun bölümünü oku. Araç adları ve komutları zamanla değişir: kullanmadan önce aracın kendi README dosyasına bak. "Hazır" yazan biçimleri betikler doğrudan işler, diğerlerinde önce ek araçla metni dışarı almak gerekir.

**Metin bir kopyadan ya da araç çıktısından okunuyorsa** `ayar.json` içine `"kaynak_klasoru"` yaz. O zaman `metin.py` oradan okur ve `yama.py` oyuna yalnızca `IS/ek/` içindekileri kurar. `cikti/` dosyalarını gerekiyorsa araçla geri paketle, sonucu `ek/` altına oyundaki yoluyla koy. `ek/` elle yenilenir: her `uygula` sonrasında tekrarla.

| Motor | Zorluk | Metin nerede | Biçim |
|---|---|---|---|
| Ren'Py | kolay | `game/tl/<dil>/*.rpy` | `renpy` hazır |
| RPG Maker MV / MZ | kolay | `data/` ya da `www/data/*.json` | `rpgmaker` hazır |
| Açık JSON, CSV, SRT | kolay | dil klasörü | `json`, `csv`, `altyazi` hazır |
| Unreal | orta | `.pak` içindeki `.locres` | araç + `csv` |
| Unity | orta, zor | varlık dosyaları ya da çalışırken çeviri | `xunity` ya da araç + `json` |
| Godot | orta | `.pck` içinde `.translation`, `.csv`, `.po` | araç + `csv` |
| GameMaker | orta, zor | `data.win` ya da yanındaki dil dosyası | araç + `json` |
| Source | orta | `resource/*_english.txt`, `closecaption_*.txt` | `ozel` |
| RPG Maker XP, VX, Ace | orta | `.rvdata2` (Ruby Marshal) | araç + `ozel` |
| Anvil (`.forge`) | zor | `LocalizationPackage_*` kayıtları | `ozel`, örneği `ornekler/ac-liberation-remastered` |
| Bilinmiyor | zor | oyuna özel arşiv | `ozel` |

**Her motorda ilk bakılacak yer:** oyunun yanında açık duran dil dosyası. `metin_adaylari` listesindekiler çoğu zaman en kısa yoldur.

**Hangi dilin yerine?** Oyunda dil listesi varsa ve yeni dil eklenebiliyorsa Türkçeyi ekle. Eklenemiyorsa İngilizcenin üzerine yaz. Kullanmayacağı başka bir dilin üzerine yazmak da olur: böylece oyunda dil değiştirerek İngilizceye dönülebilir, üstelik o dilin fontu genişletilmiş Latin harflerini taşıyor olabilir.

## Font

`ç ö ü Ç Ö Ü` Batı Avrupa fontlarının çoğunda vardır. Asıl eksik olanlar `ğ Ğ ş Ş ı İ`.

1. Font dosyası açıktaysa: `font.py <dosya>`. Eksikse aynı görünümde, bu harfleri içeren ve lisansı izin veren bir font bul (örneğin SIL OFL), `IS/ek/` altına oyundaki yoluyla koy.
2. Font bir varlık dosyasındaysa motorun aracıyla değiştir.
3. Resim tabanlı fontta (BMFont, SWF/GFx) harfi var olan parçalardan üret: `ı` noktasız `i`, `ş` çengeli `ç`'den, `ğ` işareti `ă` ya da `й`'den, `İ` noktası `Ż`'den.
4. Büyük/küçük harf: oyun metni kendisi büyütüyorsa `i` harfi `I` olur. Bunu dosyadan düzeltmek çoğu zaman mümkün değildir, kullanıcıya söyle.

## Ren'Py

Çeviri dosyaları oyunun kendi Ren'Py'si ile üretilir. Bunu **oyunun bir kopyasında** yap:

```
<kopya>\lib\py3-windows-x86_64\python.exe <kopya>\<oyun>.py <kopya> translate turkish --empty
```

`lib` altındaki klasörün adı sürüme göre değişir. `<oyun>.py`, oyunun `.exe` dosyasıyla aynı adlı dosyadır. Betikler `.rpa` arşivindeyse önce `unrpa` ile kopyaya açılır. Yalnızca `.rpyc` varsa komut çalışmayabilir, dene ve gör.

`ayar.json`: `kaynak_klasoru` kopya, `oyun_klasoru` gerçek oyun, `motor` `renpy`, desen `game/tl/turkish/**/*.rpy`. `uygula` sonrasında `cikti/game` klasörünü `ek/game` olarak kopyala.

Dili açmak için aynı `ek` klasörüne `game/zz_turkce.rpy` koy:

```
define config.language = "turkish"
```

`config.language` oyuncunun dil seçimini ezer. Font eksikse aynı dosyada:

```
translate turkish python:
    gui.text_font = "turkce.ttf"
    gui.name_text_font = "turkce.ttf"
    gui.interface_text_font = "turkce.ttf"
```

`{b}`, `{i}`, `{w}` etiketleri ve `[değişken]` korunur.

## RPG Maker MV / MZ

`"motor": "rpgmaker"`, desen `www/data/*.json` (MV) ya da `data/*.json` (MZ). Ek araç gerekmez.

- `note` alanlarına ve eklenti komutlarına dokunulmaz, eklentiler bunları okur.
- Eklentilerin metni `js/plugins.js` içinde olabilir. Oyunda İngilizce kalan yer görülürse bak.
- Mesaj penceresi satırı kendiliğinden bölmez. Satır sonunu çevirirken sen koy: yüz resmi varken yaklaşık 40, yokken 55 karakter. Denetim, oyundaki en uzun satırı aşanları gösterir.
- Bir eşyanın adını kodla arayan eklenti varsa ad çevrilince bozulabilir. Oyunda dene.
- Font: MV `www/fonts/`, MZ `fonts/`.
- Veriler `.rpgmvp` gibi şifreli resimlerden ayrıdır, JSON genellikle açıktır.

## Unity

`unity-mono` ve `unity-il2cpp` için iki yol var:

**A. Çalışırken çeviri (önce bunu düşün):** [XUnity.AutoTranslator](https://github.com/bbepis/XUnity.AutoTranslator), BepInEx ya da MelonLoader ile oyuna yüklenir. Ekranda çıkan metni `Asıl=Çeviri` satırlarıyla bir dosyaya yazar. Oyun dosyaları değişmez, güncellemeye dayanıklıdır. Eksisi: yalnızca oyunda karşılaşılan metin toplanır. Dosyayı `xunity` biçimiyle işle, içindeki otomatik çeviri servisini kapat. TextMeshPro fontu için aracın yedek font ayarına bak.

**B. Varlık dosyaları:** [UnityPy](https://github.com/K0lb3/UnityPy) ile `TextAsset` ve `MonoBehaviour` nesnelerini oku, metni `IS` içinde bir JSON'a çıkar. Yazarken nesneyi aynı kitaplıkla geri koy. IL2CPP'de tür bilgisi eksik olabilir. Oyunda I2 Localization ya da Unity Localization tablosu varsa bütün metin tek yerdedir, önce onu ara.

TextMeshPro fontu bir atlas dokusudur: `.ttf` değiştirmek yetmez. Atlasta Türkçe harf yoksa yeni atlas üretmek ya da A yolundaki yedek font gerekir.

## Unreal

1. [repak](https://github.com/trumank/repak) ile `.pak` içeriğini listele, `Content/Localization/**/*.locres` dosyasını çıkar. `.utoc/.ucas` varsa varlıklar oradadır ama `.locres` çoğunlukla `.pak` içindedir. Gerekirse [retoc](https://github.com/trumank/retoc).
2. [UnrealLocres](https://github.com/akintos/UnrealLocres) ile `.locres` dosyasını CSV yap. Sütunlar `key, source, target`: `"csv": {"anahtar": "key", "kaynak": "source", "hedef": "target"}`. Anahtar sütununu değiştirme.
3. Çeviriden sonra CSV'yi `.locres` dosyasına geri al, geri aktarılan satır sayısının sıfır olmadığını kontrol et.
4. repak ile aynı iç yolu taşıyan `<ad>_P.pak` üret, `IS/ek/<Oyun>/Content/Paks/` altına koy. Özgün `.pak` değişmez, geri alma tek dosya silmektir.

`.pak` AES ile şifreliyse dur. `{n}|plural(one=...,other=...)` kalıplarında yalnızca `one` ve `other` karşılıkları çevrilir. Türkçede sayıdan sonra çoğul eki gelmez: "3 elma".

## Godot

[gdsdecomp](https://github.com/GDRETools/gdsdecomp) `.pck` içeriğini açar. Metin genellikle tek bir çeviri CSV'sinden gelir: sütunlar anahtar ve dil kodlarıdır, `csv` biçiminde `kaynak` `en`, `hedef` `tr` ya da var olan bir dil. `.pck` şifreliyse dur.

## GameMaker

Önce `data.win` yanında dil dosyası (`.json`, `.ini`, `.csv`) ara. Yoksa [UndertaleModTool](https://github.com/UnderminersTeam/UndertaleModTool) ile dizgileri JSON'a çıkar. Dizgi havuzunda kod adları da vardır: yalnızca cümle ve menü metni olduğundan emin olduklarını çevir, gerisi oyunu bozar. Font atlası da aynı araçla değiştirilir.

## Bilinmeyen motor

Sıra şudur ve her adım öncekine dayanır:
1. En büyük dosyaların ilk baytlarına bak, bilinen bir arşiv mi (zip, zlib, lz4)? Oyunun adıyla modlama topluluğunun araçlarını ara.
2. Oyunda gördüğün ayırt edici bir cümleyi dosyalarda ara: UTF-8, UTF-16, sıkıştırılmış blokların içi.
3. Metnin çevresini çöz: uzunluk alanı, konum tablosu, sonlandırıcı, dosya boyu, sağlama toplamı.
   - Kayıtların adı varsa `locali`, `subtitle`, `language`, `text` ara. Ad yoksa tür numarası, sınıf adının CRC32'si olabilir.
   - Metin hiç görünmüyorsa şifreli sanma. Harf çifti tablosu yaygındır: bir tablo ve kısa kodlar. Kelimeler doğru, cümle karışıksa kod numarası bir kaymıştır. Kelimeler tersse çiftin sırası terstir.
   - Sayılar anlamsızsa büyük uçlu (konsol) okumayı dene.
   - Sağlama için CRC32 ve Adler-32'yi (1 ve 0 başlangıçlı) dosyada var olan bloklarla karşılaştır.
   - Aynı metnin başka dildeki paketi, kimlikleri doğrulamaya yarar.
4. `ozel:` çözücüsünü yaz. Metin uzayınca güncellenmesi gereken her alanı güncelle. `metin.py cikar` testleri geçmeden ilerleme.
5. Adına göre değil içeriğine göre ara: aynı metin birden çok dosyada bulunabilir. İşin sonunda çevrilmemiş İngilizce kalıp kalmadığını bütün dosyalarda yeniden tara.

Arşiv büyükse yalnızca metin kayıtlarını `kaynak_klasoru` altına çıkar. Önce oyunun arşiv dışındaki dosyayı okuyup okumadığını dene. Okumuyorsa paketleyici arşivi kopyalasın, yalnızca o kayıtları değiştirsin ve kalanların bayt bayt aynı olduğunu doğrulasın. Yeni kayıt eskisinden büyükse arşivin sonuna ekleyip dizini oraya yönlendir. Örnek: `ornekler/ac-liberation-remastered`.

Birkaç saatlik işten sonra 2. ya da 3. adım çözülmediyse kullanıcıya durumu dürüstçe söyle.
