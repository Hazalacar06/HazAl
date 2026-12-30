# HazAI – Yapay Zekâ Kullanım ve Prompt Kayıtları

Bu belge, erişilebilen HazAI çalışma geçmişi ve proje dosyalarıyla doğrulanabilen yapay zekâ kullanımını kaydeder. Prompt metinleri mevcut kayıttaki hâliyle korunmuştur. Geçmişte bulunmayan yanıt ayrıntıları, kullanıcı kararları ve gerekçeler tahmin edilmemiştir.

## 1. Kullanılan yapay zekâ araçları

- **GitHub Copilot (Copilot SDK in VS Code):** Bu çalışma geçmişindeki yazılım geliştirme ve dokümantasyon görevlerinde kullanılan yapay zekâ asistanı.
- **Model adı/sürümü:** Erişilebilir kayıtlarda belirtilmiyor; kullanıcı veya oturum sahibi tarafından tamamlanmalı.
- Bu kayıtlardan başka bir yapay zekâ aracı kullanıldığı doğrulanamıyor.

## 2. Prompt kayıtları

Her kayıtta promptun amacı, erişilebilen yanıt özeti, uygulama/kullanıcı kararı ve gerekçe yer alır. İlk dört tarih oturum geçmişinde yaklaşık saat bilgisiyle, beşinci tarih ise saat bilgisiyle kayıtlıdır. Uygulamanın yapıldığına dair bir yanıt, kullanıcının değişikliği kabul ettiği anlamına gelmez; ayrı bir kabul veya ret kararı yoksa bu açıkça belirtilmiştir.

### Prompt 1 — Logo iyileştirme

**Kullanım tarihi:** 2026-12-29 (16:42 UTC civarı)

**Kullanılan araç:** GitHub Copilot (Copilot SDK in VS Code; araç bilgisi belge genelindeki kayıttan alınmıştır, bu prompta özel araç izi yoktur).

**Promptun tam metni:**

```text
logoyu daha değişik profesyonel yap
```

**Amaç:** HazAl logosunun daha profesyonel bir görünüme kavuşturulmasını istemek.

**Alınan yanıtın özeti:** Erişilebilir kayıtta yalnızca logo güncellemesi sırasında önceki sunucunun kapatıldığı ve güncel sitenin 5000 portunda HTTP 200 yanıtı verdiği belirtiliyor. Yanıtın tasarım/kod değişikliklerini açıklayan bölümü kayıtta yok.

**Uygulama ve kullanıcı kararı:** Erişilebilir kayıtta logo güncellemesi sırasında sunucunun kapatıldığı belirtiliyor; hangi logo değişikliğinin yapıldığı veya önerinin kullanıcı tarafından kabul, değiştirilme ya da reddedilme durumu doğrulanamıyor.

**Karar durumu:** Doğrulanamıyor — erişilebilir kayıtta kabul, ret veya değiştirme kararı yok.

**Karar gerekçesi:** **[Eksik — kullanıcı kararı ve gerekçesi erişilebilir geçmişte kayıtlı değil.]**

### Prompt 2 — Üst navigasyon menüsü

**Kullanım tarihi:** 2026-12-29 (16:55 UTC civarı)

**Kullanılan araç:** GitHub Copilot (Copilot SDK in VS Code; araç bilgisi belge genelindeki kayıttan alınmıştır, bu prompta özel araç izi yoktur).

**Promptun tam metni:**

```text
HazAl projemin üst navigasyon menüsünü daha profesyonel, modern ve kurumsal bir görünüme dönüştürmeni istiyorum.

Mevcut logo tasarımımı, renk paletimi ve genel tasarım kimliğimi koru.

### 1. YENİ MENÜ SIRALAMASI
Menü sıralaması kesinlikle şu şekilde olsun:

1. Ana Sayfa
2. Öğrenme Merkezi
3. İçerik Oluştur
4. Hakkımızda
Mevcut menü isimlerini bu isimlerle değiştir.

### 2. NAVİGASYON TASARIMI

- Sol tarafta HazAl logosu ve marka adı bulunsun.
- Sağ tarafta menü bağlantıları yer alsın.
- Logo ve menü aynı yatay hizada olsun.
- Menü elemanları arasında dengeli boşluklar kullan.
- Menü yazıları modern, sade ve okunaklı olsun.
- Ana Sayfa bağlantısı aktif sayfada belirgin şekilde gösterilsin.
- Aktif bağlantıda açık mor arka plan ve mor yazı kullanılabilir.
- Hover durumunda yumuşak renk geçişi olsun.
- Menüde gereksiz çerçeve ve ağır gölgeler kullanma.

### 3. GÖRSEL KİMLİK
Renkler:

- Lacivert: #171B3A
- Mor: #7051E8
- Mavi: #3978F6
- Beyaz: #FFFFFF
HazAl'ın mevcut logosunu değiştirme.

### 4. MOBİL TASARIM

- Mobil ekranda menü açılır menü veya hamburger menü şeklinde çalışsın.
- Menü bağlantıları kolay tıklanabilir olsun.
- 390 px ekran genişliğinde taşma oluşmasın.
- Mobil menü klavye ile kullanılabilsin.

### 5. ANA SAYFA DÜZENİ
Ana sayfadaki büyük karşılama kartını da düzenle:

- Masaüstünde navbar sonrasında kalan görünür ekran yüksekliğini mümkün olduğunca doldursun.
- Hero kartı ilk ekrana sığsın.
- Başlık, açıklama ve butonlar rahatça görülsün.
- Sağ taraftaki yapay zekâ görseli kesilmesin.
- İçerikler dengeli hizalansın.
- Mobilde sabit yükseklik kullanarak içerikleri kesme.

### 6. TEKNİK KURALLAR

- Önce mevcut base.html ve style.css dosyalarını incele.
- Mevcut Flask route adreslerini değiştirme.
- Yalnızca menüde görünen isimleri değiştir.
- Logo tasarımını koru.
- Backend, SQLite ve API işlemlerine dokunma.
- JavaScript canlı arama özelliğini bozma.
- Diğer sayfaların tasarımını koru.
- Gereksiz kütüphane ekleme.
İşlem sonunda dört sayfada da yeni menü isimlerinin doğru göründüğünü ve bağlantıların çalıştığını kontrol et.

Hedefim HazAl'ın profesyonel bir yapay zekâ eğitim platformu gibi görünmesidir.
```

**Amaç:** Navigasyonu, menü sırasını ve mobil/masaüstü görünümünü mevcut marka kimliğini koruyarak iyileştirmek.

**Alınan yanıtın özeti:** Erişilebilir kayıtta güncelleme sırasında önceki sunucunun durduğu ve HazAI'nin 5000 portunda HTTP 200 ile yanıt verdiği belirtiliyor. Kod değişikliklerinin ayrıntılı özeti kayıtta yok.

**Uygulama ve kullanıcı kararı:** Erişilebilir kayıtta güncelleme sırasında sunucunun durduğu belirtiliyor; istenen menü ve görünüm değişikliklerinin hangi bölümünün uygulandığı veya kullanıcı tarafından kabul, değiştirilme ya da reddedilme durumu doğrulanamıyor.

**Karar durumu:** Doğrulanamıyor — erişilebilir kayıtta kabul, ret veya değiştirme kararı yok.

**Karar gerekçesi:** **[Eksik — kullanıcı kararı ve gerekçesi erişilebilir geçmişte kayıtlı değil.]**

### Prompt 3 — Arayüzü modernleştirme ve görseller

**Kullanım tarihi:** 2026-12-29 (17:45 UTC civarı)

**Kullanılan araç:** GitHub Copilot (Copilot SDK in VS Code; araç bilgisi belge genelindeki kayıttan alınmıştır, bu prompta özel araç izi yoktur).

**Promptun tam metni:**

```text
web sitesinin arayüzünü daha modern hale getir görseller ekle
```

**Amaç:** Sitenin arayüzünü modernleştirmek ve görseller eklemek.

**Alınan yanıtın özeti:** Erişilebilir kayıtta yenileme sonrasında Flask sunucusunun çalıştığı ve sitenin yeni SVG görselinin HTTP 200 döndürdüğü belirtiliyor. Görsel veya arayüz değişikliklerinin daha ayrıntılı özeti kayıtta yok.

**Uygulama ve kullanıcı kararı:** Erişilebilir kayıtta sunucunun çalıştığı ve bir SVG isteğinin başarılı olduğu belirtiliyor; arayüz/görsel değişikliklerinin ayrıntısı ve kullanıcının kabul, değiştirilme ya da ret kararı doğrulanamıyor.

**Karar durumu:** Doğrulanamıyor — erişilebilir kayıtta kabul, ret veya değiştirme kararı yok.

**Karar gerekçesi:** **[Eksik — kullanıcı kararı ve gerekçesi erişilebilir geçmişte kayıtlı değil.]**

### Prompt 4 — Ana sayfa görselinin ölçeklenmesi

**Kullanım tarihi:** 2026-12-29 (17:52 UTC civarı)

**Kullanılan araç:** GitHub Copilot (Copilot SDK in VS Code; araç bilgisi belge genelindeki kayıttan alınmıştır, bu prompta özel araç izi yoktur).

**Promptun tam metni:**

```text
anasayfadaki görseli tüm sayfaya sığdır
```

**Amaç:** Ana sayfadaki hero görselinin görünür alana sığmasını sağlamak.

**Alınan yanıtın özeti:** Görsel, kırpılmadan mevcut alana sığacak şekilde ölçeklendi; masaüstünde alanı doldurması, mobilde doğal oranını koruyarak küçülmesi hedeflendi. Yanıtta değişikliğin yalnızca `static/style.css` dosyasında yapıldığı ve CSS kontrolü ile ana sayfa HTTP 200 kontrolünün geçtiği belirtildi.

**Uygulama ve kullanıcı kararı:** Yanıt özeti `static/style.css` içinde ölçekleme değişikliğinin yapıldığını bildiriyor. Kullanıcının bu sonucu kabul ettiği, değiştirdiği veya reddettiği açıkça kaydedilmemiş.

**Karar durumu:** Doğrulanamıyor — erişilebilir kayıtta kabul, ret veya değiştirme kararı yok.

**Karar gerekçesi:** **[Eksik — kullanıcı kararı ve gerekçesi erişilebilir geçmişte kayıtlı değil.]**

### Prompt 5 — İçerik aramasını düzeltme

**Kullanım tarihi:** 2026-12-29 (19:53 UTC)

**Kullanılan araç:** GitHub Copilot (Copilot SDK in VS Code; araç bilgisi belge genelindeki kayıttan alınmıştır, bu prompta özel araç izi yoktur).

**Promptun tam metni:**

```text
HazAI projemi BPR201 Final Projesi şartnamesine uygun hale getirmeni istiyorum.

Öncelikle `static/script.js` dosyasını incele.

Arama fonksiyonunu şu kurallara göre düzelt:

1. Arama yalnızca içerik kartlarının başlıklarında çalışmalı.
2. Açıklama ve bilgi alanlarında arama yapılmamalı.
3. Büyük/küçük harf duyarsız olmalı.
4. Türkçe karakterleri doğru desteklemeli.
5. Arama kutusunun başındaki ve sonundaki boşlukları yok saymalı.
6. Kullanıcı yazdıkça sonuçlar anlık filtrelenmeli.
7. Sonuç sayacı doğru güncellenmeli.
8. Eşleşme yoksa boş sonuç mesajı gösterilmeli.
9. Temizle butonu bütün içerikleri tekrar göstermeli.
10. Yalnızca boşluk girildiğinde bütün içerikler görünmeli.
Mevcut HTML yapısını, CSS tasarımını ve çalışan diğer JavaScript fonksiyonlarını değiştirme. Gereksiz kod silme veya yeniden yazma.

Yaptığın değişiklikleri açıkla ve ilgili testleri çalıştır.
```

**Amaç:** Kütüphane aramasını şartnamedeki başlık eşleşmesi, Türkçe harf duyarlılığı, boşluk, anlık filtreleme, sayaç, boş sonuç ve temizleme davranışlarına uygun hâle getirmek.

**Alınan yanıtın özeti:** `static/script.js` içindeki kütüphane araması yalnızca başlığı arayacak şekilde değiştirildi; Türkçe yerel harf dönüşümü ve mevcut filtreleme akışı korundu. Altı Python testi, JavaScript sözdizimi kontrolü ve gerçek `updateResults` fonksiyonuyla yapılan arama davranışı kontrolleri geçti.

**Uygulama ve kullanıcı kararı:** İstenen arama değişiklikleri uygulandı ve sonraki tarayıcı testlerinde arama davranışı doğrulandı. Kullanıcının sonucu ayrıca kabul, değiştirme veya reddetme kararı erişilebilir geçmişte kayıtlı değil.

**Karar durumu:** Doğrulanamıyor — erişilebilir kayıtta kabul, ret veya değiştirme kararı yok.

**Karar gerekçesi:** **[Eksik — kullanıcı kararı ve gerekçesi erişilebilir geçmişte kayıtlı değil.]**

## Kod açıklamaları

### JavaScript event listener: arama kutusundaki `input` olayı

**Dosya:** `static/script.js`

Gerçek kod:

```javascript
searchInput.addEventListener("input", updateResults);
```

Bu dinleyici, kullanıcı arama kutusuna her karakter yazdığında veya kutu değerini değiştirdiğinde `updateResults` fonksiyonunu çağırır. Böylece sayfa yenilenmeden kartların görünürlüğü, sonuç sayacı ve eşleşme bulunamadı mesajı güncellenir.

### Arama filtreleme koşulu

**Dosya:** `static/script.js`

Gerçek kod:

```javascript
const query = searchInput.value.trim().toLocaleLowerCase("tr-TR");

for (const entry of cardEntries) {
    const searchableText = entry.title.toLocaleLowerCase("tr-TR");
    const matchesQuery = query === "" || searchableText.includes(query);
    const matchesCategory =
        selectedCategory === "all" ||
        entry.category === selectedCategory;
    const matches = matchesQuery && matchesCategory;
    entry.card.hidden = !matches;
}
```

`trim()` sorgunun başındaki ve sonundaki boşlukları kaldırır; bu nedenle boş veya yalnızca boşluk içeren sorgu arama filtresini etkisiz bırakır. `toLocaleLowerCase("tr-TR")`, Türkçe büyük/küçük harf dönüşümünü kullanır. Aranabilir metin yalnızca `entry.title` olduğundan açıklama ve bilgi alanları eşleşmeye katılmaz. Son kart görünürlüğü hem sorgunun hem seçili kategorinin eşleşmesine bağlıdır; iki koşul da sağlanmalıdır.

## BPR201 şartname kontrol özeti

- **Prompt sayısı:** Beş prompt kaydı bulunuyor; en az beş prompt koşulu karşılanıyor.
- **Tarih, amaç, tam metin ve yanıt özeti:** Beş kaydın her birinde belirtilmiş. İlk dört kayıt için saat yaklaşık olarak verilmiş; beşinci için kayıtlı saat mevcut.
- **Kullanılan araç:** Her prompta araç alanı eklendi. Araç adı yalnızca belgenin genel kaydından alınabiliyor; prompt başına bağımsız kullanım izi mevcut değil.
- **Öneri kararı ve gerekçesi:** Her promptta karar durumu açıkça “doğrulanamıyor” olarak işaretlendi. Erişilebilir geçmişte kabul/ret/değiştirme kararı ve gerekçesi bulunmadığı için bu bilgiler tamamlanmış sayılmaz; kullanıcı/oturum sahibi doğrulanmış bilgiyi eklemelidir.
- **Kod açıklamaları ve parçalar:** `static/script.js` için bir `input` event listener açıklaması ve bir arama filtreleme koşulu açıklaması, gerçek kod parçalarıyla birlikte bulunuyor.
