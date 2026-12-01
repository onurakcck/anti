# FloristMan site prototipi

`index.html` dosyasını tarayıcıda açın. Derleme veya kurulum gerekmez. İnternet erişimi olmadan sayfanın yerel stil ve betiği çalışır. Uzak örnek fotoğraflar yüklenemezse temsili CSS çizimi ve durumu açıklayan bir yazı görünür.

## Görsel kaynakları

İlham amaçlı temsili fotoğraflar [Unsplash](https://unsplash.com/license) üzerinden yüklenir.

- [Kapak](https://images.unsplash.com/photo-1525310072745-f49212b5ac6d)
- [Buketler](https://images.unsplash.com/photo-1561181286-d3fee7d55364)
- [Aranjmanlar](https://images.unsplash.com/photo-1487530811176-3780de880c2d)
- [Organizasyon](https://images.unsplash.com/photo-1519225421980-715cb0215aed)

Görseller FloristMan’in mağazasını veya çalışmalarını temsil etmez. İşletme, yayından önce bu örnekleri kendi fotoğraflarıyla değiştirmelidir. Fotoğraflar yüklenemediğinde CSS çizimi görünür.

## Mevcut durum

Yalnızca sağlanan işletme adı, adres, telefon ve Instagram bağlantısı için `LocalBusiness` yapılandırılmış verisi bulunur. Üretim adresi belirlenmeden canonical ve paylaşım görseli alanları eklenmez.

Bu yerel prototipte telefon, WhatsApp, yol tarifi ve Instagram bağlantıları işletme için sağlanan telefon, adres ve kullanıcı adına dayanır. WhatsApp bağlantıları mesaj taslağı açar. Sitede iletişim formu veya form sunucusu bulunmuyor. Bağlantıların canlı hedefleri cihaz üzerinde doğrulanmayı bekliyor. Çevrimdışı kontrol sonuçları [CONTENT_FINAL.md](CONTENT_FINAL.md) dosyasındadır.

## Yayın öncesi teslim koşulları

- İşletme sahibi, kullanım izni bulunan gerçek işletme fotoğraflarını ve paylaşım görselini sağlamalı. Fotoğraflar, açıklamalar ve alt metinler birlikte kontrol edilmeli.
- Kullanıcı, üretim alan adını ve kesin sayfa adresini sağlamalı. Canonical, Open Graph URL ve görsel alanları bu bilgilerle tamamlanmalı.
- İşletme sahibi resmî işletme adını, telefonun doğru yere yönlendiğini, etkin WhatsApp numarasını, Instagram hesabını ve mağaza harita pinini doğrulamalı. E-posta yayımlanacaksa işletme adresini sağlamalı.
- İşletme sahibi sunulan hizmetleri, fiyatları, teslimat bölgesi ve süresini, çalışma saatlerini ve yayımlanacak diğer işletme bilgilerini sağlamalı.
- İletişim formu kullanılacaksa form sunucusu ve alıcı yapılandırılmalı. Başarılı gönderim ve hata durumları uçtan uca test edilmeli.
- Gerçek mobil ve masaüstü cihazlarda telefon, WhatsApp, Instagram ve yol tarifi açılışlarını sınayın. Klavye, ekran okuyucu, dar ekran ve yakınlaştırma, odak, düşük hareket tercihi ve engellenmiş görsel yükleme senaryolarını [ACCESSIBILITY.md](ACCESSIBILITY.md) ile doğrulayın.
