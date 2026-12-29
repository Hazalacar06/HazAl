# HazAI – Yapay Zekâ Öğrenme Rehberi

HazAI, yapay zekâ kavramlarını Türkçe ve anlaşılır içeriklerle tanıtan, Flask ve SQLite ile geliştirilmiş web tabanlı bir öğrenme rehberidir. Kullanıcılar içerikleri görüntüleyebilir, başlıklara göre arayabilir ve yeni öğrenme içerikleri ekleyebilir.

## Projenin amacı

Yapay zekâ, makine öğrenmesi, üretken yapay zekâ ve prompt mühendisliği gibi konulara giriş niteliğinde güvenilir ve anlaşılır içerikler sunmak; kullanıcıların bu teknolojileri ve kullanım sınırlarını öğrenmesine yardımcı olmak.

## Hedef kitle

- Yapay zekâ hakkında temel bilgi edinmek isteyen öğrenciler
- Yapay zekâ dünyasına yeni adım atan kişiler
- Temel kavramları Türkçe ve sade bir anlatımla öğrenmek isteyen herkes

## Kullanılan teknolojiler

- **HTML** – Sayfaların yapısı
- **CSS** – Görünüm ve responsive düzen
- **JavaScript** – İçerik arama, filtreleme ve arayüz etkileşimleri
- **Python** – Uygulama ve sunucu tarafı işlemleri
- **Flask** – Web çatısı ve API uçları
- **SQLite** – İçerik ve hesap verilerinin saklanması

## Klasör ve dosya yapısı

```text
HazAl/
├── app.py                  # Flask uygulaması, sayfa rotaları ve API
├── schema.sql              # SQLite tablo ve indeks tanımları
├── seed.py                 # Başlangıç içeriklerini yükleme betiği
├── requirements.txt        # Python bağımlılıkları
├── requirements-test.txt   # Tarayıcı test bağımlılıkları
├── README.md
├── AI_NOTLARI.md
├── TEST_NOTLARI.md
├── data/
│   ├── .gitkeep
│   └── hazal.db            # İlk çalıştırmada oluşturulan yerel veritabanı
├── static/
│   ├── script.js
│   ├── style.css
│   └── *.svg               # Logo ve arayüz görselleri
├── templates/              # Flask/Jinja sayfa şablonları
│   ├── base.html
│   ├── index.html
│   ├── icerikler.html
│   ├── ekle.html
│   ├── hakkinda.html
│   ├── giris.html
│   ├── kayit.html
│   ├── profil.html
│   ├── sifremi_unuttum.html
│   └── sifre_yenile.html
├── tests/
│   ├── test_auth.py                 # Kimlik doğrulama testleri
│   └── test_project_requirements.py # BPR201 T1–T9 tarayıcı testleri
└── screenshots/
    ├── README.md
    ├── ana-sayfa.png
    ├── normal-arama.png
    ├── bos-sonuc.png
    ├── icerik-ekleme.png
    └── mobil-gorunum.png
```

`data/hazal.db` yerel çalışma veritabanıdır ve Git tarafından izlenmez.

## Veritabanı ve içeriklerin saklanması

Uygulama varsayılan olarak `data/hazal.db` SQLite dosyasını kullanır. `app.py`, Flask uygulaması oluşturulurken `schema.sql` dosyasındaki şemayı çalıştırır; veritabanı ve tablolar ilk çalıştırmada hazırlanır.

İçerikler `icerikler` tablosunda saklanır:

| Alan | Tür | Açıklama |
| --- | --- | --- |
| `id` | INTEGER | Otomatik artan birincil anahtar |
| `title` | TEXT | Boş olamayan içerik başlığı |
| `description` | TEXT | İçeriğin kısa açıklaması |
| `info` | TEXT | İçerik bilgi metni |
| `created_at` | TEXT | Kayıt zamanı; varsayılanı SQLite `CURRENT_TIMESTAMP` |

Şemada ayrıca hesaplar için `users`, parola sıfırlama için `password_reset_tokens` ve giriş denemelerini sınırlama takibi için `auth_login_attempts` tabloları bulunur. Giriş denemeleri tablosunda IP adresinin kendisi yerine hash değeri saklanır.

Başlangıç öğrenme içerikleri `seed.py` içindeki `INITIAL_CONTENTS` listesinden eklenir. Betik aynı başlık veritabanında zaten varsa o kaydı tekrar eklemez.

Ana sayfadaki toplam içerik, konu kategorisi ve öne çıkan içerik sayıları veritabanından hesaplanır; veri tabanı göstergesi kullanılan SQLite altyapısını belirtir.

## API uçları

### `GET /api/icerikler`

Veritabanındaki içerikleri `id` sırasına göre JSON dizisi olarak döndürür. Her öğe `id`, `title`, `description`, `info` ve `created_at` alanlarını içerir.

```bash
curl http://127.0.0.1:5000/api/icerikler
```

### `POST /api/icerikler`

Yeni içerik eklemek için JSON nesnesi bekler. `title`, `description` ve `info` alanlarının her biri boş olmayan bir metin olmalıdır. Başarılı ekleme `201 Created` ve kaydedilen içeriği döndürür; geçersiz veya eksik alanlar `400 Bad Request` ve `error` mesajı döndürür.

```bash
curl -X POST http://127.0.0.1:5000/api/icerikler \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Yapay Zekâya Giriş",
    "description": "Yapay zekânın temel kavramlarını tanıyın.",
    "info": "Yapay zekâ sistemleri verilerden örüntüler öğrenerek çeşitli görevleri yerine getirebilir."
  }'
```

## Kurulum

### Gereksinimler

- Python
- `pip`

### Python paketlerini yükleme

Proje kök dizininde çalıştırın:

```bash
python -m pip install -r requirements.txt
```

`requirements.txt`, Flask 3.1 veya uyumlu bir 3.x sürümünü kurar.

### Tarayıcı test bağımlılıklarını yükleme

Playwright Chromium testleri için:

```bash
python -m pip install -r requirements-test.txt
python -m playwright install chromium
```

### Veritabanını hazırlama ve başlangıç içeriklerini yükleme

`app.py` uygulama başlatılırken `schema.sql` şemasını otomatik olarak uygular. İstenirse şema Flask CLI ile ayrıca hazırlanabilir:

```bash
python -m flask --app app init-db
```

Başlangıç içeriklerini veritabanına eklemek için:

```bash
python seed.py
```

`seed.py` ayrıca şemanın hazır olmasını sağlar. Önce veritabanı/tablolar hazırlanır, ardından başlangıç kayıtları eklenir.

### Uygulamayı çalıştırma

```bash
python -m flask --app app run
```

Uygulama varsayılan olarak `http://127.0.0.1:5000` adresinde açılır.

## Testleri çalıştırma

```bash
python -m unittest discover -s tests -v
```

T1–T9 testleri geçici bir SQLite veritabanı kullanır; `data/hazal.db` içeriğini değiştirmez. Öğrenme Merkezi açıldığında içerik arama verisi `/api/icerikler` uç noktasından bir kez alınır ve filtreleme tarayıcıda yapılır. Navbar araması da aynı API yanıtını kullanır.

## Ekran görüntüleri

Teslim ekran görüntüleri `screenshots/` klasöründe tutulur. Gerekli dosya adları ve çekim açıklamaları için klasördeki `screenshots/README.md` dosyasına bakın.

## Yapılandırma notları

Geliştirme ortamında `HAZAI_SECRET_KEY` ayarlanmamışsa uygulama geçici bir anahtar üretir; bu durumda oturumlar uygulama yeniden başlatıldığında geçersiz olur. Kalıcı bir anahtar üretmek için:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Üretilen değeri gizli tutarak `HAZAI_SECRET_KEY` ortam değişkeni olarak ayarlayın; anahtarı kaynak koda veya repository'ye eklemeyin. HTTPS kullanılan üretim ortamlarında ayrıca `HAZAI_COOKIE_SECURE=true` ayarlanmalıdır.

Parola sıfırlama e-postası göndermek için SMTP yapılandırması gerekir: `HAZAI_SMTP_HOST`, `HAZAI_SMTP_FROM` ve isteğe bağlı olarak `HAZAI_SMTP_PORT` (varsayılan `587`), `HAZAI_SMTP_USERNAME`, `HAZAI_SMTP_PASSWORD` ve `HAZAI_SMTP_USE_TLS` (varsayılan `true`). SMTP yapılandırılmamışsa parola sıfırlama e-postası gönderilemez.

## GitHub repository

[HazAI GitHub repository](https://github.com/Hazalacar06/HazAl)
