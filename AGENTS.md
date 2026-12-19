# Yapay Zekâ Asistanları İçin Kurallar

Bu dosya, bu depoda çalışan her yapay zekâ aracı içindir (Claude Code, Codex, Cursor, Copilot, Gemini, ChatGPT vb.). Kod yazmadan önce tamamını oku ve uy.

## 1. Proje

FET445 Veri Madenciliği final projesi. 2015 Nepal depremi verisiyle bir binanın ağır hasar alıp almayacağını tahmin ediyoruz (ikili sınıflandırma). Üç öğrenci geliştiriyor ve **çoğu Git'e yeni**. Not, adil ve sızıntısız değerlendirmeye, yorumlamaya ve yeniden üretilebilirliğe göre veriliyor; en yüksek skora göre değil.

## 2. Her oturumun başında

1. Şunları oku: bu dosya, `docs/PLAN.md`, `CONTRIBUTING.md`.
2. Kullanıcının hangi üye olduğunu bilmiyorsan sor. İşi ve dosyaları buna göre belirlenir.

   | Üye | Dal öneki | Not defteri adının başı |
   |---|---|---|
   | Muhammet Emin Çapan | `muhammet/` | `MuhammetEminCapan_23040301106_RiskRadar_FET445_` |
   | Emin Akif Erzurumlu | `eminakif/` | `EminAkifErzurumlu_23040301074_RiskRadar_FET445_` |
   | Emre Özkaya | `emre/` | `EmreOzkaya_23040301052_RiskRadar_FET445_` |

3. `git status` ve `git branch --show-current` çalıştır. `main` dalındaysan dosya değiştirmeden önce yeni dal aç.
4. `docs/PLAN.md` içindeki iş tablosunda bu işin sahibini ve "önce bitmesi gereken" sütununu kontrol et. İş başkasınınsa ya da ön koşulu bitmediyse kullanıcıya söyle ve dur.
5. Ne yapacağını 3–5 maddeyle, sade Türkçe anlat. Sonra başla.

## 3. Asla yapma

- `main` dalına commit ya da push.
- `git push --force`, `git reset --hard`, `git clean`, `git rebase`, `git add .`, `git add -A`, `git add -f`.
- Ham veriyi (`data/` içindekiler) commit etme, başka yere yükleme ya da sohbete yapıştırma. DrivenData yeniden dağıtımı yasaklıyor ve depo herkese açık.
- Not defterinde ham satırları yazdırma (`df.head()`, `df.sample()` çıktısı gibi). Yerine `df.shape`, `df.dtypes`, `df.describe()` ve toplu tablolar kullan.
- Test kümesinde skor, grafik ya da eşik hesaplama. Test yalnızca `docs/PLAN.md` içindeki "Test kümesini açma" adımında, ekip birlikteyken açılır.
- Başka üyenin not defterini değiştirme.
- Skor, satır sayısı ya da kaynak uydurma. Çalıştırmadığın sonucu yazma. Kaynakçaya var olduğunu doğrulamadığın makaleyi ekleme.
- Şifre, token ya da API anahtarını dosyaya yazma.
- PR'ı kendiliğinden birleştirme. GitHub onay istemediği için son kontrol kullanıcıdadır: değişiklikleri özetle, birleştirme kararını kullanıcıya bırak.

## 4. Önce sor

Aşağıdakilerden biri gerekiyorsa değişiklik yapmadan önce kullanıcıya sor:

- `src/ortak.py` değişikliği. Herkesin sonucunu etkiler; birleştirmeden önce diğer iki üyenin de tamam demesi gerekir. Kullanıcıya bunu hatırlat.
- Bölme, kat sayısı, ölçüt, tohum ya da hedef tanımı değişikliği.
- Yeni paket ekleme ya da sürüm değiştirme.
- Dosya silme ya da adını değiştirme.
- Plandan farklı bir model ya da öznitelik seçimi tekniği.

## 5. Veri bilimi kuralları

- Veri yükleme, bölme, ön işleme, katlar ve ölçütler `src/ortak.py` dosyasından alınır; kopyalanmaz, yeniden yazılmaz. Dosya henüz yoksa önce o iş bitmelidir.
- Veriden öğrenen her adım (ölçekleme, kodlama, öznitelik seçimi, örnekleme) Pipeline içindedir. Önce tüm veriye `fit`, sonra çapraz doğrulama yapmak sızıntıdır.
- Alt örnekleme varsa `imblearn.pipeline.Pipeline` kullan ve örnekleyiciyi modelden hemen önce koy. scikit-learn'ün `Pipeline` sınıfı örnekleyici kabul etmez.
- `TargetEncoder` yalnızca Pipeline içinde, `cv=StratifiedKFold(5, shuffle=True, random_state=42)` ile kullanılır.
- Rastgelelik olan her yerde `random_state=42`.
- Ayar araması 60 bin satırlık ayar örneğinde, 3 katla yapılır. Sonra tüm eğitim verisinde ortak katlarla ölçülür.
- Sonuçlar ortalama ± standart sapma olarak, kukla modelle yan yana verilir. Yalnızca doğruluk (accuracy) raporlanmaz.
- ROC-AUC beklenmedik biçimde yüksekse (ör. 0,95 üstü) sevinme, önce sızıntı ara ve kullanıcıya söyle.
- Uzun sürecek işi başlatmadan önce tek katla süreyi ölç ve tahmini söyle. Model zaten `n_jobs=-1` kullanıyorsa aramada `n_jobs=1` kullan.

## 6. Kod ve not defteri

- Python 3.11, sürümler `requirements.txt` içinde. Komutları `.venv\Scripts\python` ile çalıştır.
- Adlar Türkçe, Türkçe karaktersiz, `kucuk_harf`. Yollar göreli; `C:\Users\...` yazma.
- Basit kod yaz. Kullanıcı bu kodu videoda kendisi anlatacak.
- Her kod hücresinden önce ne yaptığını ve **neden** yaptığını anlatan kısa bir metin hücresi olsun.
- Her grafikte başlık, eksen adı, birim ve altında tek cümle: ne gösteriyor, hangi kararı destekliyor.
- Defter karşılaştırma tablosuyla biter. Yorum cümlelerini taslak olarak yaz ve kullanıcıdan kendi sözleriyle düzeltmesini iste.

## 7. Git akışı

Kullanıcı Git bilmiyor olabilir. Komutları sen çalıştır, her birinin ne yaptığını tek cümleyle söyle. Terminalin yoksa komutları tek tek ver ve çıktısını iste. Windows PowerShell için her satıra bir komut yaz, `&&` kullanma.

1. Başla:
   ```powershell
   git switch main
   git pull
   git switch -c emre/rfe-secimi
   ```
2. Küçük ve anlamlı adımlarla commit at. Dosyaları adıyla ekle:
   ```powershell
   git status
   git add notebooks/EmreOzkaya_23040301052_RiskRadar_FET445_1.ipynb
   git diff --cached --stat
   git commit -m "model: RFE seçimi pipeline'a eklendi"
   ```
   Commit türleri: `veri`, `eda`, `model`, `rapor`, `duzeltme`.
3. Push'tan önce bölüm 8'deki kontrolü yap. Sonra kullanıcıya hangi dosyaların gideceğini söyle ve onayını al:
   ```powershell
   git push -u origin emre/rfe-secimi
   ```
4. PR aç: `gh pr create` ya da GitHub sitesi. `.github/pull_request_template.md` şablonunu doldur. Yapmadığın kontrolü işaretleme.

Çakışma (conflict) çıkarsa: `.ipynb` dosyasında kendin çözmeye çalışma, `git merge --abort` ile geri dön ve kullanıcıya söyle. Diğer dosyalarda iki tarafı da göster, hangisinin kalacağını sor.

Bir Git komutu hata verirse hatayı sade Türkçe açıkla. Zorlayan (`--force` gibi) bir çözüm önerme; `docs/GITHUB-REHBERI.md` içindeki "Bir şey ters giderse" bölümüne bak.

## 8. PR'dan önce kontrol

- [ ] Doğru daldayım, `main` değil
- [ ] Not defteri temiz çekirdekte baştan sona hatasız çalıştı:
      `.venv\Scripts\python -m jupyter nbconvert --to notebook --execute --inplace notebooks\DEFTER.ipynb`
- [ ] Test kümesi kullanılmadı
- [ ] Veriden öğrenen her adım Pipeline içinde
- [ ] `git diff --cached --stat` içinde veri dosyası ya da ilgisiz dosya yok
- [ ] Yollar göreli, ham satır çıktısı yok
- [ ] Yeni defter README'deki çalıştırma sırasına eklendi

## 9. İş bitince kullanıcıya söyle

1. Ne yapıldı, hangi dosyalar değişti.
2. Ne çalıştırıldı, sonuç ne. Çalıştırılmayan ya da başarısız olan ne varsa açıkça yaz.
3. Kullanıcının kodu anlayıp anlamadığını görmek için 2–3 kısa soru. Bunları videoda anlatacak.
4. Sıradaki tek adım.
