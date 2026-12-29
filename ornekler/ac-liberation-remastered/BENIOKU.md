# Assassin's Creed Liberation Remastered

Özel motorlu (Anvil, `.forge`) bir oyun için çalışan `ozel:` çözücü örneği. Başka Anvil oyunlarında biçim farklı olabilir.

1. Bu klasörü çalışma klasörü olarak kopyala, `ayar.json` içindeki iki yolu doldur.
2. `python hazirla.py`: metin paketlerini `kaynak/` altına çıkarır.
3. Skill'in normal akışı: `metin.py cikar`, `parti.py`, `denetle.py`, `metin.py uygula`.
4. `python paketle.py`: yamalı arşivi `ek/` altına yazar ve kalan kayıtların değişmediğini doğrular.
5. `yama.py kur`. Yamalı arşiv ve yedek 1,4'er GB yer tutar.

Oyunun fontunda Türkçe harfler vardır. Oyunun yazı dili İngilizce olmalıdır.

Denendi: birkaç düzine metinlik yamayla oyun açıldı ve menüde Türkçe yazı göründü. Metnin tamamı çevrilip oynanmadı. Altyazılar ve `ğ ş` harfleri ekranda görülmedi.
