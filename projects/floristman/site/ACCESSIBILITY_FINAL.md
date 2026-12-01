# FloristMan yayın öncesi erişilebilirlik kontrolü

## Yapılan değişiklikler

| Kaynak | Değişiklik ve gerekçe |
| --- | --- |
| [styles.css:14](styles.css#L14), [styles.css:87](styles.css#L87), [styles.css:96](styles.css#L96) | Uzun sözcüklerin gerektiğinde kırılması, tek sütunların içerikten bağımsız olarak daralması ve çağrı düğmelerinde metnin ortalanarak satıra sığması sağlandı. Mobil başlık ve menü düzeni 768 px'i de kapsıyor. Menü alt boşluğu mevcut düğme ve navigasyon komşuluğuna dayanıyor. |
| [styles.css:17](styles.css#L17), [styles.css:26](styles.css#L26) | Klavye odağı için açık yüzeylerde yüksek kontrastlı bordo çizgi kullanıldı. İçeriğe geç bağlantısı odaklanana kadar kırpılıyor. Ekran genişliğiyle sınırlı tutuluyor ve en az 44 px yüksekliğinde. |
| [styles.css:34](styles.css#L34), [styles.css:62](styles.css#L62) | Menü düğmesi, navigasyon, altbilgi ve metin bağlantıları için en az 44 × 44 CSS px hedef alanı tanımlandı. Altbilgi marka bağlantısının iki satırlı düzeni korundu. |
| [script.js:1](script.js#L1), [script.js:38](script.js#L38), [script.js:45](script.js#L45) | Menü kurulumu düğme, navigasyon ve medya sorgusu değişiklik olayına erişilebildiğinde çalışıyor. Eksik başlık öğesi olay kaydını engellemeden atlanıyor. CSS ile aynı 768 px eşiği kullanılıyor. |
| [script.js:6](script.js#L6), [script.js:12](script.js#L12), [script.js:24](script.js#L24), [script.js:38](script.js#L38) | Menü görünürlüğü ve `aria-expanded` birlikte güncelleniyor. Eşik geçişlerinde odak gizleme işleminden önce görünür denetime aktarılıyor. Bağlantı tıklamasında eksik hedef güvenle ele alınıyor, mevcut `tabindex` korunuyor ve odak menü kapanmadan taşınıyor. Escape açık menüyü kapatıp odağı düğmeye döndürüyor. |

## Önceki bulguların durumu

| ACCESSIBILITY.md bulgusu | Durum | Kaynak |
| --- | --- | --- |
| Masaüstüne geçerken menü odağının kaybolması | Çözüldü | Navigasyon açılıyor, odak ilk bağlantıya geçiyor ve düğme ardından gizleniyor. [script.js:12](script.js#L12) |
| Özel liste sayaçlarının duyurulması | Çözüldü | Kaynakta zaten yerel sıralı liste işaretçileri ve `::marker` stili var. [styles.css:75](styles.css#L75) |
| Yüklenmeyen görselin açıklamasının kaybolması | Çözüldü | Mevcut işleyici dekoratif zemini bırakıyor ve Türkçe hata metnine görselin alternatif açıklamasını ekliyor. Açıklama öğesi eksikse güvenle devam ediyor. [script.js:49](script.js#L49) |
| Koyu bölümde odak göstergesi kontrastı | Çözüldü | Koyu bölümün mevcut açık renkli iç çerçevesi ve alt öğelerinde uygulanan açık odak rengi korunuyor. [styles.css:65](styles.css#L65) |
| Azaltılmış hareket tercihinde görselin büyümesi | Çözüldü | Mevcut medya sorgusu geçişleri, animasyonları ve üzerine gelince büyümeyi kapatıyor. [styles.css:104](styles.css#L104) |

Durumlar kaynak ve statik kontrol sonuçlarını yansıtır. Tarayıcı ve yardımcı teknoloji doğrulaması aşağıda bekliyor.

## HTML sahibine öneri

- **Form doğrulaması — HTML sahibine devredildi.** Bu prototipin iletişim bölümü bağlantılardan oluşuyor. Kaynakta form, alan veya form hatası için ayrılmış öğe bulunmadı. Forma ihtiyaç duyulursa etiketli alanlar ve kimlikli hata öğeleri ekleyin. Hata oluştuğunda ilgili alan için `aria-invalid` ve `aria-describedby`, hata özeti için önceden mevcut bir `aria-live` bölgesi kullanın. [index.html:71](index.html#L71)

## Statik kontroller

- `node --check site/script.js` geçti.
- Yerel Node taramasında 111 CSS seçici girdisi ve sekiz JS seçici kullanımı HTML'deki etiket, sınıf, kimlik veya özniteliklerle karşılaştırıldı. Tüm seçici bileşenleri ve dahili bağlantı hedefleri bulundu. Durum ve sözde öğe seçicileri temel öğeleri üzerinden kontrol edildi. CSS ve JS eşikleri eşleşti. Form öğesi taramasında eşleşme çıkmadı.
- Node ile CSS blokları dengeli bulundu ve 225 bildirimin yapısı ile parantezleri kontrol edildi. Değişen özellik ve değerler elle gözden geçirildi. Kapanmamış blok veya geçersiz görünen özellik bulunmadı. Bu kontrol tarayıcının CSS ayrıştırıcısını çalıştırmadı.
- WCAG kontrast hesabında örneklenen metin çiftleri 6,94:1 ile 11,86:1 arasında çıktı (AA normal metin eşiği 4,5:1). Bordo odak çizgisi açık yüzeylerde 6,94:1 ile 8,94:1 arasında, koyu bölümün açık çizgisi 11,86:1 çıktı.
- Node VM içinde taklit DOM ile 320, 375 ve 768 px menü durumları, `aria-expanded`, Escape, bölüm odağı, iki yönlü eşik geçişi, eksik bağımlılıklar ve görsel hatası senaryoları geçti. Bu senaryolar piksel yerleşimini ölçmedi.
- SHA-256 karşılaştırmasında `index.html`, `ACCESSIBILITY.md` ve `CONTENT_REVIEW.md` başlangıç değerleriyle eşleşti. `git status --short` anlık kopyada Git deposu bulunmadığı için başarısız oldu (`fatal: not a git repository (or any of the parent directories): .git`). Araç yoklamasında `python` bulunamadı ve PowerShell yürütme ilkesi `npm.ps1` çalıştırmayı engelledi. Kontroller yerel Node ile tamamlandı.

## Yayın öncesi manuel test

Gerçek cihaz ve ekran okuyucu testi yapılmadı. Yayından önce tarayıcıda 320, 375 ve 768 px genişliklerde ve yüksek yakınlaştırmada yatay taşmayı, menü düzenini ve dokunma hedeflerini kontrol edin. Klavyeyle içeriğe geç bağlantısını, menü açma/kapamayı, Escape'i, bölüm bağlantılarını ve 768 px eşiğinin iki yönünde odak aktarımını deneyin. Ekran okuyucuyla liste işaretçilerini, menü durumunu ve görseller devre dışıyken hata açıklamalarını doğrulayın. Zorunlu renkler ve azaltılmış hareket tercihlerinde odak görünürlüğünü ve görsel davranışını kontrol edin.
