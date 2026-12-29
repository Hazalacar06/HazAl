# HazAI BPR201 Final Projesi Test Notları

**Son çalıştırma:** 2026-12-29 20:24 UTC

**Ortam:** Flask test sunucusu, geçici SQLite veritabanı, Playwright 1.66.1 ve headless Chromium

**Komut:** `python -m unittest discover -s tests -v`

**Sonuç:** T1–T9 geçti. Ana sayfa istatistik testi ve mevcut kimlik doğrulama testleriyle birlikte toplam 16 test geçti.

Yeni testler `tests/test_project_requirements.py` içinde tanımlıdır. Proje verilerinin etkilenmemesi için testler `data/hazal.db` yerine geçici bir SQLite veritabanı kullanır.

| Test | Girdi | Beklenen sonuç | Gerçekleşen sonuç | Durum |
| --- | --- | --- | --- | --- |
| **Ana sayfa istatistikleri** | İki içerikli test veritabanıyla ana sayfayı açma | İstatistikler veritabanı kayıtlarından/kategori sayımından hesaplanır; doğrulanmamış kullanıcı/proje/memnuniyet iddiaları gösterilmez. | İçerik, kategori ve öne çıkan içerik değerleri `2`, `2`, `2`; veri tabanı etiketi `SQLite` olarak görüntülendi. Önceki `10,000+`, `200+`, `50+`, `98%` iddiaları bulunmadı. | **GEÇTİ** |
| **T1 — Başlığa göre arama** | `İçerik Eşleşme QA`; ayrıca yalnızca açıklamada bulunan `AçıklamaYalnızca-20261229` ve yalnızca bilgide bulunan `BilgiYalnızca-20261229` | Başlık sorgusu yalnızca ilgili kartı ve 1 sonucunu gösterir. Açıklama/bilgi sorguları eşleşme üretmez. Öğrenme Merkezi açılışında tek API isteği yapılır; navbar araması aynı yanıtı kullanır. | Başlık araması 1 kart ve `1 içerik gösteriliyor.` gösterdi. Açıklama ve bilgi belirteçleriyle 0 kart gösterildi. Navbar araması açıldığında da toplam `/api/icerikler` isteği 1 olarak kaldı. | **GEÇTİ** |
| **T2 — Harf duyarlılığı ve çevre boşlukları** | `   İÇERİK EŞLEŞME QA: TESTARAMA-20261229   ` | Türkçe karakterler dâhil büyük/küçük harf farkı ve baş/son boşluklar sonucu değiştirmez; aynı tek kart bulunur. | Tek eşleşen kart ve doğru sonuç sayacı görüldü. | **GEÇTİ** |
| **T3 — Eşleşmeyen arama** | `KesinlikleEşleşmeyen-20261229` | Hiç kart görünmez, sayaç 0 olur ve boş sonuç mesajı görünür. | 0 kart, `0 içerik gösteriliyor.` ve görünür boş sonuç mesajı doğrulandı. | **GEÇTİ** |
| **T4 — Temizle ve yalnızca boşluk** | Önce `İçerik Eşleşme QA` araması; ardından **Temizle**; sonra `   ` | Temizle aramayı ve filtreyi sıfırlayıp bütün içerikleri gösterir. Yalnızca boşluk da boş sorgu gibi davranır. | Temizle sonrasında ve üç boşluk girildiğinde 2/2 kart görünür kaldı; boş sonuç mesajı gizliydi ve sayaç 2 oldu. | **GEÇTİ** |
| **T5 — Menü bağlantıları** | Ana Sayfa, Öğrenme Merkezi, İçerik Oluştur ve Hakkımızda bağlantılarına tarayıcıda tıklama | Bağlantılar sırasıyla `/`, `/icerikler`, `/ekle`, `/hakkinda` adreslerine gider. | Dört bağlantının her biri beklenen yol adına yönlendi. | **GEÇTİ** |
| **T6 — 390 px görünüm ve klavye erişilebilirliği** | 390×844 viewport; ana sayfa, içerikler, ekle ve hakkımızda; menü düğmesinde Enter/Escape; formda Tab | Dört sayfada yatay taşma olmaz. Enter menüyü açar, Escape kapatıp odağı düğmeye döndürür. Formda Tab bir sonraki alana geçer ve klavye odağı görünürdür. | Dört sayfada `document` ve `body` genişliği 390 px’i aşmadı. Enter/Escape menü durumunu ve odağı doğru yönetti; formda Tab Başlık alanından Açıklama alanına geçti ve `:focus-visible` doğrulandı. | **GEÇTİ** |
| **T7 — İçerik ekleme ve sayfa yenileme** | Form başlığı `T7 Kalıcılık İçeriği 2026-12-29`, açıklama ve bilgi metinleri; ardından Öğrenme Merkezi sayfasını açıp yenileme | İçerik başarıyla kaydedilir ve yenilemeden sonra listede kalır. | Form başarı mesajı gösterdi; içerik listede göründü ve sayfa yenilendikten sonra da görünür kaldı. | **GEÇTİ** |
| **T8 — Sunucu yeniden başlatma** | API ile `T8 Sunucu Yeniden Başlatma 2026-12-29` içeriğini kaydetme; HTTP test sunucusunu durdurup aynı SQLite dosyasını kullanan yeni Flask uygulamasıyla yeniden başlatma | Yeniden başlatma sonrası API, kaydedilmiş içeriği döndürür. | Yeni Flask uygulamasıyla sunucu yeniden başlatıldı; `GET /api/icerikler` yanıtında başlık bulundu. | **GEÇTİ** |
| **T9 — Boş başlık** | API ve form üzerinden yalnızca boşluklardan oluşan başlık; diğer alanlar geçerli | Her iki yol da 400 döndürür, `Başlık alanı boş bırakılamaz.` mesajını gösterir ve yeni kayıt oluşturmaz. | API ve form 400 döndürdü; beklenen hata metni geldi ve işlem öncesi/sonrası içerik sayısı değişmedi. | **GEÇTİ** |

## Testleri yeniden çalıştırma

Test bağımlılıklarını kurup Chromium'u hazırlayın:

```bash
python -m pip install -r requirements-test.txt
python -m playwright install chromium
```

Ardından tüm testleri çalıştırın:

```bash
python -m unittest discover -s tests -v
```
