# FloristMan ai-opera site pilotu

Bu paket ai-opera'nın Codex işçisine `floristman-order.md` görevini verir. İşçi `site/` altında statik bir web sitesi oluşturur. Gerçek yayın ve işletme görsellerinin yerleştirilmesi ayrıca yapılır.

Bu sürüm bir **tek işçi pilotudur**; henüz paralel ve gözetimsiz bir orkestratör değildir. PowerShell'i bu klasörde normal kullanıcı oturumunda (Codex Work Mode içindeki kısıtlı terminalde değil) açıp çalıştırın:

```powershell
python ai_opera.py doctor
python ai_opera.py init floristman-order.md
python ai_opera.py run
python ai_opera.py status
Get-Content .ai-opera\state.json
```

`doctor` başarısızsa `init` ve `run` komutlarını henüz çalıştırmayın. `ai-opera.config.json` içindeki Codex yolu Windows kurulumuna özgüdür. Gerekirse kurulu `codex.exe` yoluyla değiştirin. `--sandbox workspace-write` işçiye çalışma klasöründe dosya yazma yetkisi verir. Görev metni diğer dosyalara dokunmamasını söyler. Kodu ve site içeriğini yayınlamadan önce inceleyin.

Bu oturumdaki denemede Codex CLI kendi app-server istemcisini başlatırken `Erişim engellendi (os error 5)` hatası verdi. Nedeni, Work Mode içindeki kısıtlı terminalin `C:\Users\aonur\.codex\tmp` dizinine yazamamasıydı. Ayrı yazılabilir `CODEX_HOME` ile bu hata kayboldu, ancak o dizinde oturum bulunmadı ve çalışma ortamının ağı kapalıydı. Kimlik dosyalarını kopyalamayın veya sandbox'ı devre dışı bırakmayın. Güncellenen `doctor` bu iki engeli çağrıdan önce bildirir ve deneme sayısını tüketmez. Paket temiz durumla başlar; önceki başarısız denemenin `.ai-opera` kaydı eklenmez.
