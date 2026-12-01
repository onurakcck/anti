# ai-opera eşzamanlı işçi testi

`ai_opera_parallel.py` iki bağımsız görevi ayrı site kopyalarında çalıştırır. Görevler dosya sahipliği bildirir; yalnızca bu dosyalardaki değişiklikler ana `site/` klasörüne alınır. Durum atomik kaydedilir. Kesintiden sonra `prepared` çıktı aynı baytlarla tamamlanır; `running` aşaması yeni bir izole kopyada yeniden denenir. Başarısız model çağrısı otomatik tekrarlanmaz; aynı `run` komutunu yeniden vermek ikinci ve son denemedir.

FloristMan prototipi tamamlandıktan sonra normal kullanıcı PowerShell oturumunda:

```powershell
python ai_opera.py doctor
python ai_opera_parallel.py init floristman-parallel.json
python ai_opera_parallel.py run
python ai_opera_parallel.py status
python verify_site.py
```

İki paralel işçi, uygulama dosyalarını değiştirmeden bağımsız erişilebilirlik ve içerik inceleme raporlarını `site/ACCESSIBILITY.md` ile `site/CONTENT_REVIEW.md` olarak üretir. Her birinin `started` ve `completed` zamanları `.ai-opera-parallel/events.jsonl` içinde görülebilir. Paralel çalışma, işçi oturumlarının aynı anda etkin olduğu olay zamanları ve çıktılarıyla doğrulanmalıdır.

Opus planlama komutu gerçek Claude oturumunda FloristMan hedefiyle çalıştı ve iki Codex işçisini ayrı sahipliklerle başlattı. İki işçi de tamamlandı. Kota yenilenince kendiliğinden devam eden veya gece boyunca gözetimsiz çalışan nihai ai-opera henüz değildir. Yerel dosya üretimi, kalıcı durum ve iki bağımsız işçinin güvenli eşzamanlılığı doğrulandı. Yayınlama yapmaz.

## Opus hedef girişi

`goal` komutu Claude Code CLI'daki Opus'a hedefi JSON görev planına böldürür, planı doğrular ve uygun bağımsız işçileri çalıştırır. Önce tamamlanmış paralel testin durumunu yedekleyerek yeni hedef başlatmak için:

```powershell
python ai_opera_parallel.py goal floristman-goal.md --force
python ai_opera_parallel.py status
Get-Content .ai-opera-parallel\events.jsonl -Tail 12
```

Opus planı `.ai-opera-parallel/opus-plan.json` dosyasına kaydedilir. Komut hata verirse durum ve hata çıktısını inceleyin; başarısız işçi çağrısında kendiliğinden sınırsız tekrar yapmaz. Bu sürüm yalnızca yerel ve dosya sınırları belli işler için tasarlanmıştır; kota yenilenmesini bekleyerek otomatik çalışma henüz uygulanmamıştır.
