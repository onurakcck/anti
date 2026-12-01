# FloristMan yayın öncesi içerik kaydı

> **Bağımsız son kontrol (Opus işçisi sonrası):** Aşağıdaki JSON-LD'nin kaldırıldığına dair satırlar işçinin teslim anını anlatır. Son kontrolde yalnızca kullanıcı tarafından sağlanan işletme adı, telefon, adres ve Instagram bağlantısını içeren `LocalBusiness` JSON-LD yeniden eklendi; üretim URL'si, saat, teslimat ve fiyat eklenmedi. İletişim alanındaki yayın hazırlığı notu ziyaretçi metninden çıkarılıp README'deki teslim koşullarında bırakıldı. Güncel kaynak `index.html` dosyasıdır.

Yerel prototip düzeltildi. Canlı iletişim hedefleri, onaylı işletme görselleri, üretim metadata alanları ve cihaz testleri yayın öncesinde tamamlanmalı.

## Değişiklikler ve gerekçeleri

| Dosya ve satır | Değişiklik ve gerekçesi |
| --- | --- |
| index.html:7, index.html:11 | Arama ve paylaşım açıklamaları adres, iletişim ve temsili görsellerle sınırlandı. Doğrulanmamış hizmet ve WhatsApp iş akışı ifadeleri çıkarıldı. |
| index.html:13–15 | Eski LocalBusiness JSON-LD bloğu kaldırıldı. Yayın adresi ve canlı sosyal profil doğrulanınca güncel işletme verileriyle değerlendirilebilir. Canonical, og:url ve og:image alanları için kesin sayfa adresi ve onaylı paylaşım görseli bekleniyor. |
| index.html:22, index.html:60 | Menü etiketi ve tasarım bölümü metni genel tasarım ilhamına çevrildi. İşletmeye özel bir tasarım yöntemi iddiası çıkarıldı. |
| index.html:30–31 | Birlikte özel çiçek tasarlama önerisi yerine temsili örnekler anlatıldı. WhatsApp taslağı genel hizmet bilgisi sorusuna çevrildi. |
| index.html:34–35 | Kapak alt metni görselin betimine indirildi. Temsili fotoğraf açıklaması görünür olarak korundu. |
| index.html:40, index.html:44, index.html:48, index.html:52 | Koleksiyon girişi ve kartlar örnek kompozisyonları anlatıyor. Buket seçeneği, aranjman hazırlama, etkinlik çiçeklendirme ve teklif sunma imaları çıkarıldı. Kart bağlantı metinleri ve taslakları konuya özel bilgi soruları oldu. |
| index.html:64–65 | Tarih ve bütçeyle WhatsApp danışmanlığı ve birlikte hazırlama vaadi çıkarıldı. Sıralı liste, ziyaretçinin kendi çiçek fikrini şekillendirebileceği üç adıma dönüştü. |
| index.html:69 | İletişim metni WhatsApp bağlantısının taslak açtığını açıklıyor ve canlı hedeflerin yayın öncesi doğrulanacağını belirtiyor. Taslak genel işletme bilgisi soruyor. |
| README.md:3 | Yerel açılış, çevrimdışı davranış ve uzak görsel yükleme hatası açıklandı. |
| README.md:16–26 | Prototipin iletişim ve form durumu, kontrol kaydı ve yayın öncesi teslim koşulları eklendi. |

Fiyat, teslimat süresi veya bölgesi, çalışma saatleri, stok, müşteri referansı veya yorumu, ödül ve gerçek ürün fotoğrafı iddiası sayfada yer almıyor. İletişim formu ve mailto bağlantısı bulunmuyor. Telefon, adres ve Instagram kullanıcı adı [içerik incelemesinde](CONTENT_REVIEW.md) siparişte sağlandığı belirtilen değerlerdir.

## İçerik incelemesi bulguları

| CONTENT_REVIEW.md bulgusu | Durum | Kayıt |
| --- | --- | --- |
| İşletme bilgileri ve iddialar | çözüldü | Sağlanan kimlik ve iletişim verileri kullanıldı. Doğrulanmamış hizmet, danışmanlık ve iş akışı ifadeleri nötrleştirildi. Gerçek hizmet kapsamı kullanıcıdan bekleniyor. |
| İletişim bağlantıları | kullanıcı onayı bekliyor | Telefon, tam adresli harita sorgusu ve Instagram kullanıcı adı biçim kontrolünden geçti. Arama yönlendirmesi, mağaza pini ve aktif hesap cihazda doğrulanmalı. |
| WhatsApp bağlamı | kullanıcı onayı bekliyor | Beş farklı Türkçe taslak biçim ve bağlam kontrolünden geçti. Etkin alıcı ve cihazlarda taslağın açılması kullanıcı doğrulaması gerektiriyor. |
| Arama ve paylaşım metadata alanları | kısmen | Türkçe temel alanlar ve nötr açıklamalar hazır. Üretim sayfası, canonical, og:url ve og:image bekliyor. JSON-LD kaldırıldı. İleride yeniden eklenirse ülke alanı dahil onaylı işletme bilgileri kullanılmalı. |
| Görsel etiketler ve kaynak geçmişi | kısmen | Dört örnek temsili olarak işaretli ve alt metinleri betimleyici. README mevcut CDN kaynaklarını listeliyor. Fotoğraf bazında özgün kaynak, katkı sahibi, görüntülenme ve alt metinle görsel eşleşmesi çevrimdışı doğrulanamadı. Gerçek ve izinli işletme görselleri bekleniyor. |

## Erişilebilirlik

- index.html:65 sıralı listeyi native ol ve li öğeleriyle sunuyor. Mevcut styles.css:73–75 native işaretçileri biçimlendiriyor. Safari ve VoiceOver duyurusu bekliyor.
- index.html:34–35, index.html:43, index.html:47 ve index.html:51 dört fotoğrafı açıklamalarıyla eşliyor. Mevcut script.js:43–50 hata halinde açıklamaya alt metni ve yükleme durumunu ekliyor. Engellenmiş görsel isteği senaryosu tarayıcıda bekliyor.
- Mevcut script.js:11 ve styles.css:64–65, styles.css:103–106 sırasıyla menü odağı, koyu bölümde odak ve düşük hareket tercihi için kaynak düzeyinde düzeltmeler içeriyor. Bunların cihazda sınanması [erişilebilirlik incelemesinde](ACCESSIBILITY.md) belirtilen testlere dahil.

## Kullanıcının doğrulaması veya sağlaması gerekenler

- Resmî işletme adı ve açık adres, telefon yönlendirmesi, aktif WhatsApp alıcısı ve mobil ile masaüstünde taslak açılışı, Instagram hesabı, mağazanın kesin harita pini ve yayımlanacaksa e-posta adresi.
- Onaylı özel tasarım, buket, aranjman ve etkinlik hizmetleri, teklif ve danışmanlık süreci, fiyatlar, teslimat bölgesi ve süresi, çalışma saatleri ve yayımlanacaksa stok bilgileri.
- Kullanım izni olan gerçek işletme fotoğrafları, paylaşım görseli ve kesin üretim sayfası adresi.
- Form kullanılacaksa sunucu ve alıcı bilgileri. Gerçek cihaz, klavye, ekran okuyucu ve form eklenirse uçtan uca gönderim testi.

## Çevrimdışı statik kontroller

| Kontrol | Sonuç |
| --- | --- |
| Yerel href ve src | Geçti. styles.css ve script.js site/ içinde mevcut. |
| İç çapalar ve kimlikler | Geçti. 8 çapa çözüldü. 11 benzersiz id ve 0 yinelenen id. aria-controls ve aria-labelledby hedefleri mevcut. |
| CSS ve JavaScript seçicileri | Geçti. 54 id/class/data-* öznitelik kaydı önceki HTML ile aynı. 90 CSS kural grubundaki sınıf ve kimlik referansları ile JS seçici referansları mevcut. Menü ile nav komşuluğu, görsel ile açıklama, liste ve diğer bileşik ilişkiler için 8 statik yapı kontrolü geçti. |
| HTML yapısı ve metadata | Geçti. Tek h1, atlamasız başlık seviyeleri, header/nav/main/footer, dört dolu alt, tr dili, UTF-8 ve viewport bulundu. Form ve alan etiketi eşleştirmesi uygulanamaz. Canonical, JSON-LD, og:url ve og:image bulunmuyor. Open Graph değerlerinde mutlak URL bulunmuyor. |
| Dış bağlantı biçimleri | Geçti. 13 kullanım kontrol edildi. İki tel, beş WhatsApp, bir harita, bir Instagram ve dört CDN görseli. Beş WhatsApp taslağı farklı ve Türkçe karakterleri doğru çözüldü. Harita sorgusu sağlanan tam adrese çözüldü. |
| Betik sözdizimi | Geçti. node --check site/script.js çıkış kodu 0. |
| İlk komut denemeleri | git status --short başarısız oldu. Çalışma dizini Git deposu değil. Python başlatılamadı. PowerShell ile dosya düzenlendi ve Node.js ile statik doğrulama tamamlandı. İsteğe bağlı node ve py araç aramasında Node bulundu, py bulunmadı. |

### Dış hedefler (yalnızca biçim)

- tel:+905325831014 (iki bağlantı)
- https://wa.me/905325831014?text=… (beş bağlantı). Çözülen taslaklar sırasıyla “Merhaba FloristMan, iletişim ve hizmetleriniz hakkında bilgi almak istiyorum.”, “Merhaba FloristMan, buket konusunda bilgi verebilir misiniz?”, “Merhaba FloristMan, çiçek aranjmanları hakkında bilgi verebilir misiniz?”, “Merhaba FloristMan, etkinlik çiçekleri hakkında bilgi verebilir misiniz?” ve “Merhaba FloristMan, işletmeniz hakkında bilgi almak istiyorum.”
- https://www.google.com/maps/dir/?api=1&destination=Yukar%C4%B1%20Bah%C3%A7elievler%2C%2065.%20Sk.%2016%2FA%2C%2006490%20%C3%87ankaya%2FAnkara
- https://www.instagram.com/floristmancicekcilik/
- https://images.unsplash.com/photo-1525310072745-f49212b5ac6d?auto=format&fit=crop&w=1250&q=82
- https://images.unsplash.com/photo-1561181286-d3fee7d55364?auto=format&fit=crop&w=850&q=82
- https://images.unsplash.com/photo-1487530811176-3780de880c2d?auto=format&fit=crop&w=850&q=82
- https://images.unsplash.com/photo-1519225421980-715cb0215aed?auto=format&fit=crop&w=850&q=82

Harici istek gönderilmedi. Canlı hedefler, render ve yardımcı teknoloji davranışı bu kontrollerin kapsamı dışındadır.
