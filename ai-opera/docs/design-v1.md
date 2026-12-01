# ai-opera v1 — Kota duyarlı orkestrasyon tasarımı

Tarih: 1 Aralık 2026
Durum: Tasarım; çalıştırılabilir sistem henüz kurulmadı.

## 1. Hedef ve sınırlar

ai-opera, Windows üzerindeki mevcut Claude Pro, ChatGPT Plus/Codex ve Google AI Pro/Antigravity oturumlarını kullanarak yazılım işlerini planlar, uygular ve doğrular. Aboneliklerin ayrı kotalarını takip eder; ücretli API kullanımına kendiliğinden geçmez. Görsel üretim ile UI/UX tasarımı ve uygulaması Antigravity'nin sahipliğindedir. Projeye özgü bilgi dosyalarda ve Git geçmişinde tutulur. Terminal yalnızca kısa durum gösterir.

İlk sürüm tek kullanıcı ve tek proje üzerinde çalışır. Varsayılan eşzamanlı işçi sayısı birdir; bağımsız dosya sahipliği verilebiliyorsa ikiye çıkar. Daha yüksek paralellik ölçüm ve açık yapılandırma gerektirir.

## 2. Model yönlendirme tablosu

### Yönetim ilkesi

Opus, ai-opera'nın her zaman tek karar merciidir: hedefi yorumlar, planı oluşturur, işleri böler, işçilere yazılı emir ve görev verir, öncelikleri ve dosya sahipliğini belirler, gelen sonuçları değerlendirir ve sonraki adımı seçer. Bu yetki yalnızca gece çalışması veya istisnai mimari kararlarla sınırlı değildir. Küçük işlerde bile Opus görev sınırlarını ve bitmiş tanımını belirler; gereksiz uzun plan üretmez.

Haiku, Sonnet, Codex ve Antigravity işçidir. Verilen görevi, açık dosya ve araç izinlerini ve kabul kriterlerini uygularlar. Kendi başlarına ürün kararı, mimari tercih, görev genişletme, başka işçiye emir verme, model değiştirme veya yayınlama kararı alamazlar. Opus'un emrinde tarif edilmeyen bir karar gerekiyorsa değişiklik yapmadan kısa seçenek/etki raporu döndürürler. Opus kararını dosyaya kaydeder ve yeni veya güncellenmiş emri verir. Açıkça tarif edilmiş mekanik uygulama adımları için her satırda yeniden onay aranmaz.

| İş | Varsayılan | Geçiş koşulu |
| --- | --- | --- |
| Hedef yorumu, plan, görev/emir, öncelik, kapsam ve çatışan sonuçların kararı | Claude Opus | Her görev Opus'un sınırları belirli emriyle başlar; Opus karar ve teslim kapılarında yeniden çağrılır. |
| Dosya/simge bulma, kısa özet, sınıflandırma, mekanik kontrol | Claude Haiku | Claude kotası dar ise ve uygun OpenAI kotası varsa GPT-6 Luna. |
| Sınırları belirli iş mantığı, API, veritabanı ve rutin hata düzeltme | Claude Sonnet | Claude kotası dar ise uygun Codex modeli; seçimin doğruluğu küçük görevle sınanır. |
| Görsel üretim, marka varlıkları, UI/UX araştırması ve tasarımı | Antigravity | Tasarım brief'i, marka kuralları, ekran kapsamı ve kabul kriterleri verilir; genel kod işlerine atanmaz. |
| UI uygulaması, responsive düzen ve görsel doğrulama | Antigravity | İlgili sayfa/bileşen dosyalarının sahipliğini alır; davranış ve entegrasyon sözleşmeleri Sonnet/Codex ile önceden belirlenir. |
| Görsel dışı masaüstü otomasyonu veya gerektiğinde bağımsız ekran incelemesi | GPT-6.1 Terra | Antigravity'nin sahip olduğu UI işine kendiliğinden ikinci uygulayıcı olarak atanmaz; açık gerekçe gerekir. |
| Kritik kodun bağımsız incelemesi | Codex, göreve uygun güçlü model | Basit işlerde ikinci AI incelemesi zorunlu değildir. |

Terra, OpenAI hattıdır; Claude Code'un yerel alt ajan modeli değildir. ai-opera onu yalnızca gerekçeli yardımcı görev için ayrı Codex oturumu olarak çalıştırır. Görsel ve UI/UX işlerinin varsayılan sahibi Antigravity'dir; Terra bu hattın varsayılan yedeği veya tasarım lideri değildir. Haiku ve Opus aynı Claude Pro kullanım havuzunu paylaşır. `Luna`, `Terra` ve diğer model adları kurulum sırasında ilgili CLI'daki mevcut model listesiyle doğrulanır; varsayılanlar sürümden bağımsız sabit kimlikler olarak kabul edilmez.

### UI/UX iş sözleşmesi

Opus hedef kitleyi, ekranları, kullanıcı akışını, tasarım kısıtlarını ve bitmiş tanımını kısa bir brief'e dönüştürür. Antigravity görsel referansları araştırır, gerekli tasarım seçeneklerini Opus'a sunar; Opus'un belirlediği tasarım çerçevesinde görsel varlıkları üretir veya seçer, kendisine ait sayfa ve bileşenleri uygular, masaüstü ve mobil görünümü doğrular. Sonnet/Codex, Opus'un belirlediği API, veritabanı ve iş mantığı sözleşmelerini uygular. İki hattın ortak dosyaları ve entegrasyon noktaları uygulama başlamadan sahipliğe ayrılır.

Antigravity tesliminde ekranların yolları, değişen dosyalar, varlık lisansı/kaynağı, mobil ve masaüstü kontrol sonucu, erişilebilirlik notları ve açık sorunlar yer alır. UI kararının doğrulanması yalnızca derleme/test sonucuna dayanmaz; gerçek ekran görünümü de incelenir. Kullanıcıya sunulan görsel kararlar Opus tarafından kısa teslim raporuyla birleştirilir.

## 3. İş sınıfları ve çağrı bütçesi

| Sınıf | Örnek | Varsayılan akış |
| --- | --- | --- |
| S0 — küçük | Tek dosyalık açık düzenleme veya kısa arama | Opus kısa emir verir; Haiku/Sonnet uygular; sonuç Opus'un kabul kuralına göre denetlenir. |
| S1 — orta | Sınırları açık özellik, birkaç dosyalı hata veya bir ekran | Opus bir plan; işin türüne göre bir Sonnet/Codex veya Antigravity işçi; ilgili test ve görünüm kontrolü; kısa sonuç. |
| S2 — kritik | Ödeme, kimlik doğrulama, veri göçü, karmaşık mimari veya çok ekranlı kullanıcı akışı | Opus plan; ayrık işçiler gerekirse en fazla iki paralel; yerel test ve UI görünüm kontrolü; riskine göre bağımsız Codex incelemesi; çelişki varsa Opus kararı. |

Opus'un planı, emri, kabul kriteri ve işçi sahipliği `gorev.md` içinde yazılır. Her işçi yalnızca ilgili dosyaları okur. Aynı dosyaya iki işçi yazmaz. Eşzamanlı yazım gerekiyorsa ayrı Git worktree kullanılır. İşçi raporu en fazla: değişen dosyalar, test komutu/sonucu, açık risk ve karar gerektiren seçenekler alanlarından oluşur. İşçinin önerisi emir sayılmaz; yeni görevi yalnızca Opus verir. Ham terminal çıktısı liderin bağlamına taşınmaz; log dosyasında tutulur.

Bir işçi aynı engelde iki başarısız denemeden sonra durur ve kısa hata raporu verir. Opus yeni yaklaşım seçer. Yeni ajan açmak, birleştirme maliyetiyle birlikte gerekçelendirilir.

### Opus kotasını koruyan emir yöntemi

Opus her satır, dosya veya araç çağrısı için yeniden çalıştırılmaz. Başlangıçta bir veya birkaç bağımsız, sınırları belirli görev paketini tek kısa oturumda planlar; paketlerin her birine önceden izin verilmiş mekanik varyantları ve başarısızlık halinde durma koşulunu yazar. İşçi paketi uygular, test eder ve kısa sonuç döner. Opus yalnızca paket tesliminde, yeni kapsam/mimari/ürün kararı gerektiğinde veya hata eşiği aşıldığında çağrılır. Aynı kararlar `.ai-opera/kararlar.md` içinde saklanır ve yeniden sorulmaz. Bu çağrı azaltımı karar yetkisini işçiye devretmez.

Claude Pro havuzunda Opus, Sonnet ve Haiku kullanımı birbirini etkiler. Opus için ayrılan bir kota payı ve görev başına azami karar turu yapılandırılır. Bu pay tükenirse yeni emir üretimi durur; önceden verilmiş emirlerin dışına çıkılmaz. Ölçüm yokken kesin token veya yüzde tasarrufu iddia edilmez; pilotta Opus çağrı sayısı, oturum süresi ve tamamlanan görev başına kullanım gözlenir.

## 4. Kota koruması

1. Windows'ta Win-CodexBar CLI, Claude Pro, ChatGPT Plus/Codex ve Google AI Pro/Antigravity için ana kota gözlem kaynağıdır. Çalıştırıcı sağlayıcının oturum ve kullanım durumunu CLI'ın yapılandırılmış çıktısından alır. Kaynak yoksa `bilinmiyor` yazar; kalan kotayı uydurmaz.
2. `uygun`, `düşük`, `sınırda`, `tükendi`, `bilinmiyor` durumları kullanılır. Sayısal eşikler ancak güvenilir bir yüzde/limit okunabiliyorsa uygulanır ve kullanıcı tarafından yapılandırılır.
3. `düşük` durumda yeni paralel iş başlatılmaz; Opus kısa kararlar ve tek seferde net emirlerle kotasını korur. `sınırda` durumda iş mevcut adımın güvenli kapanışına yönlendirilir. Opus kotası tükendiğinde işçiler yeni karar üretemez; yalnızca önceden verilmiş, bağımsız ve sınırları kesin görevleri bitirebilir. Sonrasında karar kuyruğu ve ilerleme kaydedilir, Opus kotası yenilenene kadar beklenir.
4. Başka aboneliğe yönlendirme yalnızca göreve uygun ve o hesapta doğrulanmış erişim varsa yapılır. Ücretli API anahtarı, kredi veya sağlayıcı fallback'i otomatik açılmaz.
5. Kullanımın gerçek etkisi görev, bağlam ve araç çıktısına göre değiştiği için tasarım sabit “işçi başına token” varsayımına dayanmaz. Görev sonunda kullanılan model, süre, deneme ve mevcutsa kullanım ölçümü kaydedilir.

### CodexBar bağlantısı (Windows)

Özgün CodexBar masaüstü uygulaması macOS içindir. Windows'ta `nesszer/Win-CodexBar` sürümünün `codexbar-cli.exe` aracı kullanılır. Kurulum ve kimlik doğrulama ancak kaynak ve sürüm doğrulandıktan sonra yapılır. ai-opera, yalnızca etkinleştirilen üç sağlayıcıyı okur: `claude`, `codex`, `antigravity`. `gemini` göstergesi Antigravity kotasıyla eş kabul edilmez. Antigravity'nin kendi içindeki Gemini ve Claude/GPT model aileleri ayrı kota pencereleri olarak dönerse, görevin kullandığı aileye ait en kısıtlayıcı geçerli pencere esas alınır.

Örnek doğrulama komutları: `codexbar-cli usage -p claude --json`, `codexbar-cli usage -p codex --json`, `codexbar-cli usage -p antigravity --json`. Çıktı şeması ve sağlayıcı adları kurulu sürümde `codexbar-cli --help` ve bir örnek çağrıyla doğrulanır. Ayrıştırıcı yalnızca yüzdeye bakmaz: kaynak, ölçüm zamanı, pencere türü, sıfırlanma zamanı, hesap kimliği eşleşmesi ve hata/çevrimdışı işaretini de kontrol eder. Beş saatlik veya haftalık pencerelerden biri tükenmişse ilgili havuz tükenmiş sayılır. Bayat önbellek, çevrimdışı tahmin, yetkisiz hesap veya eksik pencere otomatik olarak `uygun` kabul edilmez.

CodexBar görünürlük ve yönlendirme girdisi sağlar; nihai kota otoritesi sağlayıcı hesabının kendi kullanım ekranıdır. Çalıştırıcı CodexBar verisiyle yerel `claude`/`codex` durumunu karşılaştırabilir; çelişki varsa yeni uzun görev başlatmaz ve `bilinmiyor` gösterir. Kota sorgusu başarısızsa işlem başarısızlığını modele açıklatmak için yeni bir AI çağrısı yapılmaz.

Win-CodexBar üçüncü taraf yazılımdır ve sağlayıcı oturum bilgilerine erişebilir. İlk kurulumda yalnızca gerekli üç sağlayıcı açılır; mümkünse mevcut yerel CLI oturumları veya yerel Antigravity kaynağı tercih edilir. Tarayıcı çerezi ve API anahtarı ithali otomatik yapılmaz. CLI'ın JSON çıktısı ham olarak loglara veya işçi promptlarına yazılmaz; yalnızca gereken kota özeti ve zaman damgası geçirilir.

## 5. Oturum hafızası

`CLAUDE.md` kısa kalıcı kuralları ve belge haritasını; `AGENTS.md` Codex'in aynı güvenlik ve bitmiş tanımı kurallarını içerir. `docs/mimari.md` güncel mimariyi; `.ai-opera/kararlar.md` kalıcı kararları; `.ai-opera/gorev.md` yalnızca aktif hedefi; `.ai-opera/devir.md` biten oturumun kısa özetini taşır. `.ai-opera/logs/` ham çalıştırma kayıtları içindir ve varsayılan olarak modele okunmaz.

Bir aşama bitince test ve Git durumu kaydedilir, devir notu güncellenir, sonra yeni Claude Code oturumu açılır. `/resume` veya `--continue` eski konuşma geçmişini de taşır; temiz bağlam için kullanılmaz. Yeni oturum yalnızca kalıcı dosyaları, Git durumunu ve gereken kaynak dosyalarını okur. Uzun tek oturum bağlamı dolarsa otomatik sıkıştırma olabileceğinden aşamalar sınırlı tutulur; “hiç sıkıştırma olmaz” garantisi verilmez.

## 6. Durum ve karar kapıları

Tek satırlık örnek durum:

`ai-opera | S1 ürün ekranı | Antigravity: UI uyguluyor | Sonnet: API hazır | kullanım AG: %42 | Claude: %68 | Codex: %81 | görünüm: bekliyor`

Bu satır yerel süreç olayları ve geçerli CodexBar ölçümlerinden üretilir; görüntülemek için model çağrısı yapılmaz. Örnek yüzdeler gerçek ölçüm değildir. Üç havuzdan birinin ölçümü geçersizse yüzdesi yerine `?` ve gerekirse `bayat` yazılır. Ayrıntı isteyen kullanıcı log veya görev dosyasını açabilir.

Yayınlama, üretim veritabanı değişikliği, ödeme entegrasyonu veya harici sisteme yazma işlemleri plan ve testten sonra ayrı karar kapısına gelir. Kodun yerel uygulanması ve doğrulanması bu kapıyı beklemez.

### Gece çalışması ve karar devri

`/goal` önce Opus tarafından ölçülebilir iş paketlerine çevrilir. Her paket için hedef, kapsam, değiştirilebilir dosyalar, izinli komutlar, kabul testi, deneme sınırı ve durma koşulu yazılır. İşçiler yalnızca bu emri yürütür. Beklenmedik belirsizlikte işi durdurup seçenekleri Opus'a yollar; Opus mevcutsa karar verir ve kayda geçirir. Opus kotası yoksa yalnızca önceden emredilmiş bağımsız paketler yürütülür; hiçbir işçi Opus'un yerine karar vermez. Kota yenilenince yönetici kalıcı görev ve Git/test durumunu okuyup Opus'a karar kuyruğunu sunar; Opus yeni emirlerle devam ettirir. Otomatik devam için ayrı bir çalıştırıcı, hata sınıflandırması, geri deneme ve kalıcı kontrol noktası gerekir; `/goal` tek başına bu garantiyi vermez.

## 7. İlk çalışır sürüm için teslimat ölçütleri

1. Windows PowerShell üzerinde tek komutla görev başlatma ve tek satır durum görüntüleme.
2. Claude ve Codex abonelik oturumları ile model erişiminin yerel olarak doğrulanması; Antigravity entegrasyonunun gerçek CLI yetenekleriyle ayrı sınanması.
3. S0 işinin kısa bir Opus emriyle, S1 işinin Opus planı ve emirleriyle tamamlanması; işçilerin emir dışı karar almadan belirsizliği Opus'a devretmesi.
4. Haiku'nun örnek metin taramasıyla, Antigravity'nin örnek UI ekranı ve görsel varlık göreviyle, Terra'nın ise ayrı görsel dışı bilgisayar göreviyle yönlendirilmesinin doğrulanması.
5. Dosya sahipliği, işçi deneme sınırı, log ve devir notunun fiilen çalışması.
6. Kota belirsiz veya tükenmişken ücretli API'ye sessiz geçiş olmaması.
7. Test ve bağımsız inceleme kararlarının iş sınıfına göre uygulanması; sonuçların Git diff'i, test çıktısı ve UI için gerçek ekran kontrolüyle gözlenmesi.
8. Antigravity ile Sonnet/Codex işçilerinin aynı dosyayı eşzamanlı değiştirmemesi; UI ve iş mantığı entegrasyonunun sözleşmeyle doğrulanması.
9. Win-CodexBar'ın üç sağlayıcı için yapılandırılmış çıktı vermesi, doğru hesapları göstermesi ve Antigravity model ailelerini ayırabilmesi kurulu Windows sürümünde sınanır. Bayat, eksik ve çelişkili veri durumlarının yeni görev başlatmayı güvenli biçimde sınırladığı test edilir.

Bu belge mimari karardır; mevcut aboneliklerin tam kota miktarını, model erişimini, Win-CodexBar'ın bu bilgisayarda kurulu/kimliği doğrulanmış olduğunu veya Antigravity'nin komut satırından otomatik görev kabul edeceğini varsaymaz. Bunlar kurulum doğrulamasında ölçülür.
