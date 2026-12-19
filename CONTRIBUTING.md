# Ekip Kuralları

Ekip: Muhammet Emin Çapan, Emin Akif Erzurumlu, Emre Özkaya.
Kim ne yapıyor, hangi sırayla: [docs/PLAN.md](docs/PLAN.md)
Git bilmiyorsan: [docs/GITHUB-REHBERI.md](docs/GITHUB-REHBERI.md)
Yapay zekâ kullanıyorsan: [AGENTS.md](AGENTS.md)

## Bozulmayacak 6 kural

1. **`main` dalına doğrudan push yok.** Her değişiklik dal ve PR ile girer.
2. **Ham veri depoya girmez.** DrivenData yeniden dağıtımı yasaklıyor ve depo herkese açık. `data/` klasörü `.gitignore` içinde; `git add -f` kullanma. Not defterinde satır satır ham veri de yazdırma.
3. **Test kümesi kilitli.** Son adıma kadar kimse test skoru hesaplamaz. Model ve ayar seçimi yalnızca çapraz doğrulamayla yapılır.
4. **Her şey Pipeline içinde öğrenilir.** Ölçekleme, kodlama, öznitelik seçimi ve örnekleme tüm veriye `fit` edilmez. `TargetEncoder` hiçbir zaman Pipeline dışında kullanılmaz. Karar eşiği de testte değil, kat dışı tahminlerde seçilir.
5. **Ortak kod tek yerde.** Bölme, ön işleme, katlar ve ölçütler `src/ortak.py` dosyasından gelir. Kendi not defterine kopyalayıp değiştirme.
6. **Anlamadığın kodu ekleme.** Yapay zekâdan ya da internetten alsan da videoda sen anlatacaksın.

## Günlük çalışma

```
git switch main
git pull
git switch -c emre/rfe-secimi
# çalış, kaydet
git add notebooks/EmreOzkaya_23040301052_RiskRadar_FET445_1.ipynb
git commit -m "model: RFE seçimi pipeline'a eklendi"
git push -u origin emre/rfe-secimi
```

Sonra GitHub'da PR aç. `git add .` yerine dosya adını yaz; yanlış dosya girmesin.

**Dal adı:** `isim/kisa-konu`, küçük harf, Türkçe karakter yok. Örnek: `eminakif/eda`, `muhammet/ortak-pipeline`, `emre/kmeans`.

**Commit mesajı:** `tür: ne yapıldı`. Kısa ve Türkçe.

| Tür | Ne için |
|---|---|
| `veri` | yükleme, temizleme, bölme |
| `eda` | grafik ve keşif |
| `model` | öznitelik seçimi, model, ayar |
| `rapor` | rapor, README, belgeler |
| `duzeltme` | hata düzeltme |

## PR kuralları

- Bir PR tek iş yapar. Küçük PR, büyük PR'dan iyidir.
- Onay zorunlu değil. PR şablonundaki kontrolleri bitirince kendi PR'ını kendin birleştirirsin. Emin değilsen arkadaşından bakmasını iste.
- `src/ortak.py` değişecekse birleştirmeden **önce** gruba yaz ve diğer iki üyenin tamam demesini bekle. GitHub bunu zorlamaz. O dosya değişince herkesin sonucu değişir; birleştikten sonra herkes not defterini yeniden çalıştırır.
- Bakması istenen kişi 24 saat içinde bakar. Bakamıyorsa grupta haber verir.
- "Squash and merge" ile birleştir, sonra dalı sil.

Birleştirmeden önce şunlara bak: sızıntı var mı, test kümesine dokunulmuş mu, ham veri girmiş mi, grafiklerde başlık ve eksen adı var mı.

## Not defterleri

- Adlandırma hocanın kuralı: `AdSoyad_OgrenciNo_RiskRadar_FET445_1.ipynb`
- **Bir not defterinin tek sahibi vardır.** Başkasının defterini düzenleme; isteğini PR yorumuna yaz. `.ipynb` çakışmalarını çözmek çok zor.
- PR açmadan önce **Restart Kernel and Run All Cells**. Hatasız bitmeli. Çıktılar kayıtlı kalsın.
- Yollar göreli: `../data/raw/train_values.csv`. `C:\Users\...` yazma.
- Her grafikte başlık, eksen adı, birim ve altında tek cümle: ne gösteriyor, hangi kararı destekliyor.
- Defter karşılaştırma tablosu ve 3–4 cümle yorumla biter.

## Kod

- Python 3.11. Paketler `requirements.txt` içindeki sürümlerle kurulur. Yeni paket gerekiyorsa aynı PR'da listeye eklenir.
- Rastgelelik olan her yerde `random_state=42`. Tek istisna `TargetEncoder`: ona `cv=StratifiedKFold(5, shuffle=True, random_state=42)` verilir, kendi `random_state` parametresi kalkıyor.
- Değişken ve fonksiyon adları Türkçe, Türkçe karaktersiz, `kucuk_harf`.
- İki defterde kullanılan kod `src/` altına taşınır.

## İletişim

- Her iş bir GitHub Issue'dur ve bir sahibi vardır. PR açıklamasına `Closes #numara` yaz; iş kendiliğinden kapanır.
- Bir işte **yarım gün** takılırsan gruba yaz, tek başına bekleme.
- Tarihe yetişmeyecek işi son gün değil, fark ettiğin gün söyle.
- Ölçüt, bölme ya da plan değişikliği üç kişinin onayıyla yapılır ve `docs/PLAN.md` güncellenir.

## Bir iş ne zaman bitti sayılır?

- [ ] Kod temiz bir çekirdekte baştan sona çalışıyor
- [ ] Sonuçlar not defterinde yorumlanmış
- [ ] PR birleştirilmiş, iş `main` dalına girmiş
- [ ] Raporun ilgili bölümü için 2–3 cümle not bırakılmış
