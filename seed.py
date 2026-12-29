from app import app, get_db, init_db


INITIAL_CONTENTS = [
    (
        "Yapay Zekâ Nedir?",
        "Yapay zekânın temel amacını ve günlük yaşamdaki yerini keşfedin.",
        "Yapay zekâ, bilgisayar sistemlerinin öğrenme, örüntü tanıma ve karar verme gibi "
        "insan zekâsıyla ilişkilendirilen görevleri yerine getirmesini sağlayan yöntemlerin "
        "genel adıdır. Bir sistemin yapay zekâ kullanması, onun insan gibi düşündüğü "
        "anlamına gelmez; sonuçları eğitim verilerine ve tasarımına bağlıdır.",
    ),
    (
        "Makine Öğrenmesi",
        "Verilerden örüntü öğrenen sistemlerin nasıl çalıştığına giriş yapın.",
        "Makine öğrenmesi, bilgisayarlara her kuralı tek tek yazmak yerine örnek verilerden "
        "tahmin veya sınıflandırma yapmayı öğretir. Eğitim verisinin çeşitliliği ve kalitesi "
        "modelin başarısını etkiler; öğrenilen örüntüler yeni verilere her zaman doğru "
        "genellenmeyebilir.",
    ),
    (
        "Üretken Yapay Zekâ",
        "Metin, görsel ve başka içerikler üretebilen modelleri tanıyın.",
        "Üretken yapay zekâ modelleri, eğitim sırasında öğrendikleri örüntülere dayanarak "
        "yeni içerikler oluşturur. Üretilen yanıtlar akıcı görünse bile hatalı veya "
        "uydurulmuş bilgiler içerebilir; önemli bilgiler güvenilir kaynaklardan "
        "doğrulanmalıdır.",
    ),
    (
        "Prompt Mühendisliği",
        "Yapay zekâ araçlarına açık ve işe yarar istemler yazmanın temellerini öğrenin.",
        "İyi bir istem; amacı, bağlamı, hedef kitleyi ve beklenen çıktı biçimini açıkça "
        "belirtir. İstenen görev küçük adımlara ayrıldığında ve sınırlar net yazıldığında "
        "yanıtlar daha kullanışlı olabilir. İstem geliştirme çoğu zaman deneme ve "
        "iyileştirme gerektirir.",
    ),
    (
        "Yapay Zekâda Etik ve Güvenli Kullanım",
        "Önyargı, gizlilik ve doğrulama konularında bilinçli hareket edin.",
        "Yapay zekâ çıktıları önyargı taşıyabilir ve özel bilgileri paylaşmak gizlilik "
        "riski oluşturabilir. Kişisel veya hassas verileri gereksiz yere araçlara "
        "girmeyin, önemli kararları yalnızca otomatik çıktılara dayandırmayın ve "
        "kullandığınız bilgileri uygun kaynaklarla kontrol edin.",
    ),
    (
        "Yapay Zekâ Temelleri: Veri, Model ve Tahmin",
        "Yapay zekâ sistemlerinde verinin, modelin ve üretilen sonucun nasıl ilişkilendiğini öğrenin.",
        "Bir model, eğitim sırasında örnek verilerdeki örüntüleri öğrenir ve yeni girdiler "
        "için tahmin ya da sınıflandırma üretir. Sonuç; verinin kapsamına, modelin "
        "tasarımına ve görevin nasıl tanımlandığına bağlıdır. Model çıktısını insan "
        "yargısı veya kesin gerçek olarak değerlendirmemek gerekir.",
    ),
    (
        "Yapay Zekâ Temelleri: Model Çıktılarını Değerlendirme",
        "Bir yapay zekâ yanıtının amaca uygun ve güvenilir olup olmadığını değerlendirin.",
        "Bir çıktıyı değerlendirirken doğruluk, güncellik, eksiksizlik ve görevle uyuma "
        "bakın. Modelin emin bir dille yazması yanıtın doğru olduğunu kanıtlamaz. "
        "Önemli kararları etkileyen bilgileri bağımsız ve güvenilir kaynaklarla "
        "karşılaştırın; belirsizlik varsa bunu açıkça belirtin.",
    ),
    (
        "Makine Öğrenmesinde Eğitim, Doğrulama ve Test",
        "Veri kümelerinin model geliştirme ve değerlendirme sürecindeki rollerini keşfedin.",
        "Eğitim verisi modelin örüntü öğrenmesinde, doğrulama verisi geliştirme "
        "tercihlerinin karşılaştırılmasında kullanılır. Ayrı tutulan test verisi ise "
        "son değerlendirmeyi destekler. Test verisini geliştirme sırasında tekrar tekrar "
        "kullanmak ölçümün güvenilirliğini düşürebilir; benzer kayıtların kümeler "
        "arasında sızmamasına da dikkat edilmelidir.",
    ),
    (
        "Makine Öğrenmesi Türleri: Denetimli ve Denetimsiz Öğrenme",
        "Etiketli ve etiketsiz verilerle öğrenme yaklaşımlarının farklarını tanıyın.",
        "Denetimli öğrenmede örnekler, doğru yanıtı gösteren etiketlerle sunulur ve model "
        "bu örneklerden tahmin yapmayı öğrenir. Denetimsiz öğrenme, etiketsiz verilerde "
        "benzerlik veya kümelenme gibi yapıları araştırır. Uygun yöntem; hedefe, "
        "verinin niteliğine ve sonuçların nasıl kullanılacağına göre seçilir.",
    ),
    (
        "Üretken Yapay Zekâda Büyük Dil Modelleri",
        "Metin üreten modellerin temel çalışma fikrini ve sınırlarını anlayın.",
        "Büyük dil modelleri metni parçalara ayırır ve bağlam içinde sıradaki parçaya "
        "ilişkin olasılıksal tahminler üretir. Bu yaklaşım akıcı yanıtlar sağlayabilir; "
        "ancak modelin her yanıtı doğrulanmış bir bilgi kaynağından aldığı anlamına "
        "gelmez. Kaynak, tarih veya kesinlik gereken konularda çıktıyı ayrıca kontrol edin.",
    ),
    (
        "Üretken Yapay Zekâ ile Görsel Oluşturma",
        "Metin istemlerinden görsel üreten sistemlerin olanaklarını ve dikkat noktalarını öğrenin.",
        "Görsel üretim sistemleri, istemdeki konu, kompozisyon, ışık ve stil gibi "
        "ip uçlarını kullanarak yeni görseller oluşturabilir. Sonuç her zaman istemdeki "
        "ayrıntıları doğru yansıtmayabilir; özellikle yazı, el ve küçük ayrıntılarda "
        "hatalar görülebilir. Kullanım öncesinde doğruluk, izinler ve kullanım koşullarını "
        "gözden geçirin.",
    ),
    (
        "Prompt Mühendisliğinde Rol, Bağlam ve Biçim",
        "İstemlerde rolü, gerekli bağlamı ve beklenen yanıt biçimini netleştirin.",
        "Daha kullanışlı bir istem; yapılacak işi, gerekli bağlamı, hedef kitleyi ve "
        "çıktı biçimini belirtir. Örneğin kısa bir özet istiyorsanız uzunluğu ve "
        "kullanılacak dili de söyleyin. Gereksiz kişisel veya gizli bilgileri bağlam "
        "olarak eklemeyin; istemi küçük denemelerle iyileştirin.",
    ),
    (
        "Prompt Mühendisliğinde İterasyon ve Değerlendirme",
        "İlk yanıtı ölçütlerle inceleyip istemi adım adım geliştirmeyi deneyin.",
        "İlk istemden sonra yanıtın hangi bölümünün yararlı, eksik veya hatalı olduğunu "
        "belirleyin. Ardından tek seferde bir değişkeni; örneğin kapsamı, örnekleri ya da "
        "biçimi değiştirerek yeniden deneyin. Başarı ölçütünü önceden tanımlamak "
        "karşılaştırmayı kolaylaştırır; önemli sonuçları yine de bağımsız olarak "
        "doğrulayın.",
    ),
    (
        "Sorumlu Yapay Zekâ: Önyargı ve Adalet",
        "Veri ve tasarım tercihlerinin farklı grupları nasıl etkileyebileceğini inceleyin.",
        "Eğitim verilerindeki eksiklikler ve geçmişteki eşitsizlikler model sonuçlarına "
        "yansıyabilir. Tek bir genel başarı ölçümü, gruplar arasındaki farklılıkları "
        "gizleyebilir. Sistem önemli kararları etkiliyorsa farklı gruplardaki performansı "
        "inceleyin, sınırlamaları açıklayın ve insan denetimini koruyun.",
    ),
    (
        "Yapay Zekâda Gizlilik ve Güvenli Kullanım",
        "Kişisel ve hassas bilgileri yapay zekâ araçlarıyla paylaşırken dikkatli olun.",
        "Bir araca metin veya dosya göndermeden önce hangi verilerin paylaşıldığını ve "
        "aracın veri politikalarını kontrol edin. Kimlik bilgilerini, sağlık veya finans "
        "verilerini ve başkalarına ait özel bilgileri gereksiz yere paylaşmayın. "
        "Mümkünse veriyi anonimleştirin ve kurumunuzun güvenlik kurallarına uyun.",
    ),
]


def seed_database():
    with app.app_context():
        init_db()
        db = get_db()

        for title, description, info in INITIAL_CONTENTS:
            exists = db.execute(
                "SELECT 1 FROM icerikler WHERE title = ? LIMIT 1", (title,)
            ).fetchone()
            if exists is None:
                db.execute(
                    "INSERT INTO icerikler (title, description, info) "
                    "VALUES (?, ?, ?)",
                    (title, description, info),
                )

        db.commit()


if __name__ == "__main__":
    seed_database()
    print("Başlangıç içerikleri veritabanına eklendi.")
