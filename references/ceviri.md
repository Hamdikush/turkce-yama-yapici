# Çeviri kuralları

Parti dosyasındaki her satır: `en` çevrilecek metin, `tur` (`ui`, `diyalog`, `ad`, `aciklama`), `kim` konuşan, `yer` dosya ve anahtar, varsa `hata` önceki denemenin neden reddedildiği. Satırlar oyundaki sıradadır, komşu satırlar çoğu zaman aynı konuşmadır.

## Doğal Türkçe

- Kelimeyi değil anlamı çevir. Ölçü: bu durumda bir Türk ne derdi? "Shoot to kill!" → "Vur emri verildi!"
- Dublaj dili kullanma: "lanet olsun", "hey dostum", "kahretsin", "sanırım" yığmak, her cümlede "sen" ve "ben".
- Deyim, espri ve kelime oyununu karşılığıyla değiştir. Karşılığı yoksa anlamı koru, espriyi zorlama.
- Küfrün şiddeti asıldaki kadar olsun. Kullanıcı sansür istediyse ona uy.
- Sen/siz ilişkisini karakter çifti başına bir kez seç, `kurallar.md` dosyasına yaz ve koru.
- Özet yapma, ekleme yapma, satır atlama.

## Oyun kodları

- `%s`, `{0}`, `{isim}`, `<b>`, `\C[2]`, `[oyuncu]` gibi kodlar aynen ve aynı sayıda kalır, yeri değişebilir.
- Sıralı `%s %d` kodlarının **sırası değişmez**. Numaralı olanlar (`%1$s`, `{0}`) taşınabilir.
- Değişkene ek yapıştırma, ünlü uyumu bilinemez: `{isim}'e verdin` yerine `Verdiğin kişi: {isim}`. `%s öldürdün` yerine `Öldürülen: %s`.
- Sayıdan sonra çoğul eki gelmez: `{0} düşman kaldı`.
- `%50` Türkçede yüzde işareti önde yazılır. Metin `50%%` biçimindeyse `%%50` olur.
- Satır sonları: arayüzde aslındaki sayıyı koru, konuşmada satır uzunluğunu dengele.

## Harfler

- `İ/i` ve `I/ı` ayrı harflerdir. BÜYÜK HARFLİ metin büyük kalır: `KİLİT`, `IŞIK`, `SEÇİM`. Büyütmeyi kodla yapıyorsan önce `i→İ`, `ı→I` değiştir.
- Büyük harfli sözcüğe gelen ek de büyüktür: `ANKARA'DA`.
- Kesme işareti yalnızca özel adlarda: `Heller'ın`, ama `yeşil bölgede`.
- Oyunun fontunda olmayabilecek tırnak ve tireden kaçın: düz `'` ve `"` kullan.

## Uzunluk

- Arayüz (`ui`, `ad`): aslından en çok %20-30 uzun. Sığmıyorsa kısalt: "Ayarlar", "Devam", "Çıkış".
- Altyazı: hızlı okunur. Anlam kaybolmadan kısaltılabiliyorsa kısalt.

## Tutarlılık

- `sozluk` terimleri her yerde aynı. Sözlük değeri kelimenin kökü olsun, ek alınca da eşleşsin: `"tendril": "dokuna"` hem dokunaç hem dokunacı bulur. Birden çok karşılık için liste ver.
- Kişi, yer ve marka adları çevrilmez. Anlam taşıyan takma adlara kullanıcıyla karar ver.
- Düğme ve menü adları metin içinde geçerken menüdeki yazımla aynı olmalı.

## Sık yapılan hatalar

| İngilizce | Yanlış | Doğru (bağlama göre) |
|---|---|---|
| Resume | Özgeçmiş | Devam et |
| Back (menü) | Sırt | Geri |
| Fire! | Yangın! | Ateş! |
| Clear! | Açık! | Temiz! |
| Copy that | Kopyala | Anlaşıldı |
| Challenge | Mücadele | Meydan okuma |
| Save | Kurtar | Kaydet |
| Miss (dövüş) | Bayan | Iska |
| Level | Düzey / Bölüm | Oyunda hangisiyse, hep aynı |
