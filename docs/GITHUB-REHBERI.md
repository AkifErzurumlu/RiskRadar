# GitHub Rehberi (hiç bilmeyenler için)

## Beş kelime

| Kelime | Anlamı |
|---|---|
| **Repo (depo)** | Projenin GitHub'daki klasörü |
| **Branch (dal)** | Senin çalışma kopyan. Burada yaptığın, birleştirene kadar kimseyi etkilemez |
| **Commit** | Kayıt noktası: "şunu yaptım" |
| **Push** | Kayıtlarını GitHub'a gönderme |
| **Pull Request (PR)** | "İşim bitti, bakıp ana projeye ekleyelim" isteği |

`main` ana dal, yani projenin sağlam hâli. Oraya doğrudan yazılamaz, GitHub engeller. Her iş kendi dalında yapılır, PR ile girer.

## Bir kere yapılacaklar

Komutları PowerShell'e **tek tek** yaz.

**1. Programları kur.** Sonra PowerShell'i kapatıp yeniden aç.

```powershell
winget install --id Git.Git -e
winget install --id GitHub.cli -e
winget install --id Python.Python.3.11 -e
```

**2. Daveti kabul et:** https://github.com/AkifErzurumlu/RiskRadar/invitations

**3. GitHub'a giriş yap.** Açılan sorularda GitHub.com, HTTPS ve tarayıcıyla girişi seç.

```powershell
gh auth login
```

**4. Kendini tanıt.** Depo herkese açık olduğu için e-postan görünür. Görünmesin istersen https://github.com/settings/emails sayfasındaki `...@users.noreply.github.com` adresini yaz.

```powershell
git config --global user.name "Adın Soyadın"
git config --global user.email "epostan@ornek.com"
```

**5. Projeyi indir.** OneDrive ya da Masaüstü içine koyma, sorun çıkarır.

```powershell
mkdir C:\projeler
cd C:\projeler
gh repo clone AkifErzurumlu/RiskRadar
cd RiskRadar
```

**6. Python ortamını kur.** Birkaç dakika sürer.

```powershell
py -3.11 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

**7. Veriyi indir:** [data/README.md](../data/README.md)

## Her işte yapılacaklar

Önce proje klasörüne gir: `cd C:\projeler\RiskRadar`

**1. Güncel hâli al ve dalını aç.**

```powershell
git switch main
git pull
git switch -c emre/rfe-secimi
```

Dal adı `isim/konu`: küçük harf, boşluk ve Türkçe karakter yok. İsim kısmı `muhammet`, `eminakif` ya da `emre`.

**2. Çalış.** Not defteri açmak için:

```powershell
.venv\Scripts\python -m jupyter lab
```

**3. Kaydet.** Önce neyin değiştiğine bak, sonra yalnızca kendi dosyanı ekle.

```powershell
git status
git add notebooks/EmreOzkaya_23040301052_RiskRadar_FET445_1.ipynb
git commit -m "model: RFE secimi eklendi"
```

`git add .` yazma; yanlış dosya girebilir. Her anlamlı adımda bir commit at.

**4. Gönder.**

```powershell
git push -u origin emre/rfe-secimi
```

Aynı dalda sonraki gönderimlerde yalnızca `git push` yeter.

**5. PR aç.**

```powershell
gh pr create --web
```

Açılan sayfada başlığı ve şablonu doldur, **Create pull request** düğmesine bas. Linki gruba at.

**6. Kontrol et ve birleştir.** **Files changed** sekmesinde yalnızca kendi dosyaların mı var, bak. `src/ortak.py` değiştiyse önce grupta diğer ikisinin tamam demesini bekle. Sonra PR sayfasında **Squash and merge**, ardından **Delete branch**. Sonra:

```powershell
git switch main
git pull
```

Yeni iş için 1. adıma dön. Birleşmiş dalda çalışmaya devam etme.

## Arkadaşının PR'ına bakma (isteğe bağlı)

1. https://github.com/AkifErzurumlu/RiskRadar/pulls sayfasından PR'ı aç.
2. **Files changed** sekmesinde değişiklikleri oku. Anlamadığın satırın yanındaki `+` ile soru yaz.
3. Sağ üstteki inceleme düğmesine bas. **Approve** onay, **Request changes** düzeltme isteğidir.

Kendi PR'ını onaylayamazsın. Düzeltme istenirse yeni PR açma; aynı dalda düzelt, commit at, `git push` yap. PR kendiliğinden güncellenir.

## Bir şey ters giderse

**Yanlışlıkla `main` üzerinde çalıştım, commit atmadım.** Değişikliklerin yeni dala taşınır:

```powershell
git switch -c emre/konu
```

**`main` üzerinde commit attım ama göndermedim.** Commit'in yeni dalda kalır, `main` eski hâline döner:

```powershell
git switch -c emre/konu
git fetch
git branch -f main origin/main
```

**Yanlış dosyayı `git add` ile ekledim.** Dosya silinmez, yalnızca listeden çıkar:

```powershell
git restore --staged DOSYA_ADI
```

**PR sayfası çakışma (conflict) diyor.** `main` senden sonra değişmiş. Kendi dalındayken:

```powershell
git fetch
git merge origin/main
```

Çakışma `.ipynb` dosyasındaysa uğraşma, geri dön ve gruba yaz:

```powershell
git merge --abort
```

**Push reddedildi.** Bir dal ya da yetki sorunu vardır. `--force` yazma. `git status` çıktısını gruba at.

**Veri dosyasını commit'ledim.** Push yapma, hemen gruba yaz.

**Hiçbir şey anlamadım.** Hiçbir şey silme. `git status` çıktısını kopyalayıp gruba ya da yapay zekâna ver.
