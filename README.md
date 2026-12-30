# Türkçe Yama Yapıcı

Bilgisayarındaki bir oyuna Türkçe altyazı ve menü yaması yapan yapay zekâ skill'i. Oyunu seçersin; metni bulma, çevirme, denetleme ve kurma işini Claude yürütür, oyun içindeki kontrolü birlikte yaparsınız.

*An agent skill that makes Turkish fan translations for single-player PC games you own. Instructions are in Turkish.*

## Ne yapar?

- Oyunun motorunu bulur ve işin kolay mı, zor mu, olmaz mı olduğunu baştan söyler.
- Bütün metni çevirmeden önce ana menüde küçük bir deneme yapar: `ğ ş ı İ` görünüyor mu?
- Çeviriyi denetler: bozulan `{isim}` ve `%s` kodları, eksik satır, taşan menü yazısı, tutarsız terim, `{isim}'e` gibi ek hataları.
- İstersen uzun çeviriyi birkaç agent'a böler ve çeviriyi, onu yapmamış ayrı bir agent'a okutur. Agent desteği yoksa tek başına çalışır.
- Kurmadan önce yedek alır. Tek komutla oyunu bayt bayt eski haline döndürür. Oyun güncellenmişse hiçbir şeye dokunmaz.

## Hangi oyunlar?

| Durum | Motor |
|---|---|
| Betikler doğrudan işler | RPG Maker MV/MZ, Ren'Py, açık JSON / CSV / SRT dosyası olan oyunlar |
| Ek ücretsiz araç gerekir | Unreal, Unity, Godot, GameMaker |
| Çözücüsü hazır | Assassin's Creed Liberation Remastered |
| Zor, sonuç garanti değil | Kendi özel motoru olan diğer oyunlar |
| Yapmaz | Çevrimiçi ve hile korumalı oyunlar, şifreli dosyalar |

Ses dublajı ve resimlerin içindeki yazılar kapsam dışıdır.

## Kurulum

```
git clone https://github.com/Hamdikush/turkce-yama-yapici "$HOME/.claude/skills/turkce-yama-yapici"
```

Python 3.8+ gerekir, başka paket gerekmez. Sonra Claude Code'a yaz: **"Şu oyunu Türkçe yap: ..."**

Uzun oyunlarda çeviri çok kullanım harcar. Skill başlamadan önce kelime sayısını söyler.

## Ne kadar denendi?

- `python test/test.py`: uydurma küçük oyunlarla çıkarma, çeviri, kurma, geri alma ve hata durumları.
- Yöntem, [Prototype 2 Türkçe yaması](https://github.com/Hamdikush/prototype2-turkce-yama) yapılırken ortaya çıktı. Betikler o oyunun metin dosyasının bir kopyasında 3.467 metinle baştan sona çalıştırıldı.
- Assassin's Creed Liberation Remastered: skill'in tanımadığı bir oyunda sıfırdan denendi. 5.454 metin çıkarıldı, birkaç düzinesi çevrilip kuruldu, oyun açıldı ve menüde Türkçe yazı göründü. Oyunun tamamı çevrilmedi.
- Agent'larla çalışma: aynı oyundan 40 satırı iki agent çevirdi, bir agent 34 satırı okudu. Uzun bir oyunda denenmedi.
- Ren'Py, RPG Maker, Unity, Unreal, Godot ve GameMaker yolları **henüz gerçek bir oyunda baştan sona denenmedi**. Denersen sonucu Issues bölümüne yaz.

## Bilmen gerekenler

Yalnızca sahip olduğun oyunlarda kullan. Bu repoda hiçbir oyun dosyası yoktur. Değiştirilmiş oyun dosyaları hak sahibinin içeriğini taşır, onları paylaşma. Oyunun kullanım koşulları değişikliği yasaklıyor olabilir.

MIT lisansı.
