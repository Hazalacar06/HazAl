# HazAI Test Notları

**Tarih:** 2026-12-29  
**Ortam:** Flask uygulaması, SQLite (`data/hazal.db`), `http://127.0.0.1:5002`, Playwright Chromium  
**Genel sonuç:** T1–T9 ve ek kontroller geçti.

| Test | Beklenen sonuç | Gerçekleşen sonuç | Durum |
|---|---|---|---|
| T1 — Başlığa göre arama | Aranan başlıkla eşleşen içerik görünür. | `İçerik Eşleşme QA: TestArama-20261229` araması tek eşleşen kartı gösterdi. | **GEÇTİ** |
| T2 — Büyük/küçük harf ve çevre boşlukları | Arama harf duyarsız çalışır; baştaki ve sondaki boşluklar sonucu etkilemez. | `   İÇERİK EŞLEŞME qa: testarama-20261229   ` araması aynı tek kartı gösterdi. | **GEÇTİ** |
| T3 — Eşleşmeyen arama | Sonuç bulunamadığında boş sonuç mesajı görünür. | Benzersiz eşleşmeyen sorguda “Bu arama ve kategoriyle eşleşen içerik bulunamadı” mesajı görünür oldu. | **GEÇTİ** |
| T4 — Temizle ve yalnızca boşluk | Temizle tüm içerikleri geri getirir; boşluklardan oluşan sorgu boş arama gibi değerlendirilir. | Temizle 16/16 kartı gösterdi. Yalnızca boşluk girildiğinde de 16/16 kart görünür kaldı ve boş durum gizliydi. | **GEÇTİ** |
| T5 — Navbar yönlendirmeleri | Ana Sayfa, İçerikler, Ekle ve Hakkında bağlantıları doğru sayfalara gider. | Ana Sayfa → `/`; Öğrenme Merkezi/İçerikler → `/icerikler`; İçerik Oluştur/Ekle → `/ekle`; Hakkımızda → `/hakkinda`. Her bağlantı tarayıcıda tıklandı ve hedef yol doğrulandı. | **GEÇTİ** |
| T6 — 390 px yatay taşma | Dört ana sayfada yatay taşma oluşmaz. | Ana Sayfa, Öğrenme Merkezi, Ekle ve Hakkımızda için viewport, document ve body genişlikleri 390 px ölçüldü. | **GEÇTİ** |
| T6 — Klavye odağı ve form etiketleri | Tab ile menü ve form alanlarında gezinilir; görünür odak ve çalışan etiket ilişkileri bulunur. | Tab ile menü düğmesine ve açılan menü bağlantısına ulaşıldı; Enter menüyü açtı. Klavye odağı görünürdü. Formda başlık, açıklama ve bilgi alanlarına Tab ile ulaşıldı; üç label doğru kontrole bağlıydı ve başlık etiketi tıklanınca başlık alanı odaklandı. | **GEÇTİ** |
| T7 — İçerik ekleme ve kayıt | Yeni içerik SQLite’a kaydedilir ve içerik listesinde görünür. | API POST `201` döndürdü. SQLite kaydı `(id=16, title=İçerik Eşleşme QA: TestArama-20261229)` olarak doğrulandı; Öğrenme Merkezi HTML’inde göründü. Test kaydı veritabanında bırakıldı. | **GEÇTİ** |
| T8 — Sunucu yeniden başlatma ve kalıcılık | Sunucu yeniden başladıktan sonra içerik korunur. | Flask yeniden başlatıldı. Sonrasında API GET 16 kayıt döndürdü; test içeriği hem SQLite’ta hem API’de hem de Öğrenme Merkezi sayfasında bulundu. | **GEÇTİ** |
| T9 — Boş başlık doğrulaması | API `400` döndürür; kullanıcıya anlaşılır hata gösterilir. | API POST `400` ve `Başlık alanı boş bırakılamaz.` mesajını döndürdü. Boş başlıklı form gönderimi de `400` ve aynı anlaşılır hata metnini gösterdi. | **GEÇTİ** |

## Ek kontroller

| Kontrol | Beklenen sonuç | Gerçekleşen sonuç | Durum |
|---|---|---|---|
| Dört ana sayfa | Ana Sayfa, Öğrenme Merkezi, Ekle ve Hakkında açılır. | Dört sayfanın her biri HTTP `200` döndürdü. | **GEÇTİ** |
| CSS ve JavaScript | Ortak stil ve script dosyaları yüklenir. | Dört sayfada `style.css` ve `script.js` HTTP `200` döndürdü; yeniden başlatma sonrası da ikisi HTTP `200` döndürdü. | **GEÇTİ** |
| Tarayıcı konsolu | JavaScript çalışma zamanı veya console hatası oluşmaz. | Playwright Chromium ile sayfa ve etkileşim kontrollerinde 0 console error ve 0 page error kaydedildi. | **GEÇTİ** |
| Flask/API kayıtları | Sayfa ve API isteklerinde sunucu hatası oluşmaz. | Yeniden başlatma sonrası dört sayfa ve statik dosyalar HTTP `200`; API GET `200`, boş başlık POST `400` döndürdü. İncelenen terminal çıktısında traceback veya sunucu hatası yoktu. | **GEÇTİ** |
| API POST/GET | Geçerli kayıt eklenir ve GET yanıtında bulunur. | Geçerli POST `201` ile `id=16` oluşturdu; yeniden başlatma sonrası GET yanıtında aynı kayıt bulundu. | **GEÇTİ** |

## Not

Flask başlangıcında `HAZAI_SECRET_KEY` tanımlı olmadığı uyarısı görüldü. Uygulama çalışıyor; ancak kalıcı oturumlar için bu ortam değişkeni tanımlanmalıdır. Bu uyarı test başarısızlığı değildir.
