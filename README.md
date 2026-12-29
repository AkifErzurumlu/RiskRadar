# RiskRadar

Bir binanın yapısal özelliklerine bakarak depremde ağır hasar alıp almayacağını tahmin ediyoruz.

FET445 Veri Madenciliği final projesi. Veri: 2015 Nepal depremi, [Richter's Predictor, DrivenData](https://www.drivendata.org/competitions/57/nepal-earthquake/).

**Ekip:** Muhammet Emin Çapan, Emin Akif Erzurumlu, Emre Özkaya

## Proje çıktıları

- [Proje raporu](EminAkifErzurumlu_23040301074_RiskRadar_FET445_ProjectReport.pdf)
- [PowerPoint sunumu](EminAkifErzurumlu_23040301074_RiskRadar_FET445_Presentation.pptx)
- Sunum videosu: [YouTube](https://youtu.be/hxrd5cs0Q9U), [MP4](EminAkifErzurumlu_23040301074_RiskRadar_FET445_Presentation.mp4)

## Veri seti

[Richter's Predictor: Modeling Earthquake Damage, DrivenData](https://www.drivendata.org/competitions/57/nepal-earthquake/): 260.601 bina, 38 öznitelik.

- **Neden depoda değil?** Yarışma kuralları verinin yayımlanmasını ve yeniden dağıtılmasını yasaklıyor.
- **Nasıl edinilir?** DrivenData'ya ücretsiz üye olup yarışmaya katılan herkes aynı iki dosyayı indirebilir. Adımlar: [data/README.md](data/README.md).
- **İçinde ne var?** Her sütunun anlamı, türü, eksik değer yüzdesi ve rolü [veri sözlüğünde](docs/VERI-SOZLUGU.md).

## Ekip üyesiysen buradan başla

1. **[GitHub rehberini](docs/GITHUB-REHBERI.md) aç** ve "Bir kere yapılacaklar" bölümünü bitir. Hiç Git bilmiyorsan da yeter.
2. **[Planda](docs/PLAN.md) kendi işini bul:** ne yapacaksın, kimi bekliyorsun.
3. **[Ekip kurallarını](CONTRIBUTING.md) oku.** Kısa.
4. **Yapay zekânı başlat** (aşağıda).

## Yapay zekâ ile çalışma

Kurallar [AGENTS.md](AGENTS.md) dosyasında. Claude Code, Codex, Cursor, Copilot ve Gemini CLI gibi araçları **proje klasörünün içinde** aç. Yine de her yeni sohbete şu mesajla başla, kuralları okuduğundan emin ol:

```text
Ben [ADIN SOYADIN]. Önce AGENTS.md, docs/PLAN.md ve CONTRIBUTING.md dosyalarını
baştan sona oku. Sonra bana şunları sade Türkçe yaz:
1. Uyman gereken en önemli 5 kural
2. Plandaki sıradaki işim ve başlamak için neyi beklediğim
3. Bu iş için açacağın dalın adı
Git bilmiyorum; komutları sen çalıştır ve ne yaptığını tek cümleyle anlat.
Ben "başla" demeden dosya değiştirme.
```

ChatGPT gibi dosyaları göremeyen bir site kullanıyorsan `AGENTS.md` ve `docs/PLAN.md` içeriğini de sohbete yapıştır. **Ham veriyi yapıştırma ya da yükleme**, yarışma kuralları yasaklıyor.

Yapay zekâ yazsa da kodun sahibi sensin: videoda sen anlatacaksın. Anlamadığın satırı sor, anlamadan PR açma.

## En önemli 6 kural

1. `main` dalına doğrudan yazılmaz. Her iş kendi dalında yapılır, PR ile girer. Onay şart değil.
2. Ham veri depoya girmez.
3. Test kümesine son adıma kadar kimse bakmaz.
4. Ölçekleme, kodlama, öznitelik seçimi ve örnekleme Pipeline içinde yapılır.
5. Ortak kod `src/ortak.py` dosyasındadır; kopyalanmaz, haber vermeden değiştirilmez.
6. Herkes yalnızca kendi not defterini düzenler.

## Bir iş nasıl ilerler?

```text
main'i güncelle → dal aç → çalış → commit → push → PR aç → kontrol et → birleştir
```

Komutları adım adım [GitHub rehberinde](docs/GITHUB-REHBERI.md).

## Projeyi çalıştırma

Python 3.11 gerekir.

```powershell
git clone https://github.com/AkifErzurumlu/RiskRadar.git
cd RiskRadar
py -3.11 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m jupyter lab
```

Veri depoda yok; [data/README.md](data/README.md) adımlarıyla indirilir.

**Not defterlerini çalıştırma sırası:**

1. `notebooks/EminAkifErzurumlu_23040301074_RiskRadar_FET445_1.ipynb`: keşifsel veri analizi
2. `notebooks/EminAkifErzurumlu_23040301074_RiskRadar_FET445_2.ipynb`: L1 ile öznitelik seçimi ve model karşılaştırması
3. `notebooks/MuhammetEminCapan_23040301106_RiskRadar_FET445_1.ipynb`: filtre yolu ve filtre teknikleri (yaklaşık 20 dakika sürer)
4. `notebooks/EmreOzkaya_23040301052_RiskRadar_FET445_1.ipynb`: sarmalayıcı yol (RFE, ileri seçim, geri eleme) ve modeller (Emin Akif'in bilgisayarında yaklaşık 7 saat sürdü; en uzunu geri eleme, yaklaşık 3 saat)
5. `notebooks/EmreOzkaya_23040301052_RiskRadar_FET445_2.ipynb`: K-Means risk profilleri (yaklaşık 1 dakika sürer)
6. `notebooks/MuhammetEminCapan_23040301106_RiskRadar_FET445_2.ipynb`: coğrafi kodsuz deneme ve bölge bazında başarı (yaklaşık 30 dakika sürer)
7. `notebooks/EminAkifErzurumlu_23040301074_RiskRadar_FET445_3.ipynb`: kazanan modelin hata analizi ve permütasyon önemi (yaklaşık 2 dakika sürer)

## Klasörler

| Yol | İçerik |
|---|---|
| `data/` | Ham veri (yalnızca kendi bilgisayarında) |
| `src/` | Ortak kod (`ortak.py`: veri yükleme, bölme, ön işleme, katlar, ölçütler; `ortak_set.py`: 10 teknik tablosu ve ortak öznitelik seti, yaklaşık 6 dakika; `son_test.py`: ekip karşılaştırması, karar eşikleri ve test kümesinin bir kez açılması) |
| `notebooks/` | Üyelerin not defterleri |
| `docs/` | Plan, GitHub rehberi ve veri sözlüğü |
| `AGENTS.md` | Yapay zekâ kuralları. `CLAUDE.md` ve `GEMINI.md` buraya yönlendirir |
