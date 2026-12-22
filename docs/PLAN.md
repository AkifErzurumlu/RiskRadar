# Geliştirme Planı

**Soru:** Bir binanın yapısal özelliklerine bakarak depremde ağır hasar alıp almayacağını tahmin edebilir miyiz?
**Hedef:** `agir_hasar` = 1 (`damage_grade` 3), 0 (`damage_grade` 1–2)
**Başarı ölçütü:** Test ROC-AUC en az 0,80 ve temel modelin (0,50) açıkça üzerinde

Gün yok: işler sırayla, mümkün olan en kısa sürede biter. Sırayı "Önce bitmesi gereken" sütunu belirler.

## Ortak kararlar

| Konu | Karar |
|---|---|
| Bölme | Tüm veri, hedefe göre katmanlı, %80 eğitim / %20 test, `random_state=42` |
| Ayar arama | 60 bin satırlık katmanlı eğitim örneği, 3 katlı ÇD, skor ROC-AUC |
| Karşılaştırma | Ayarlanmış modeller, tüm eğitim verisi, `RepeatedStratifiedKFold(n_splits=5, n_repeats=3, random_state=42)` |
| Birincil ölçüt | ROC-AUC |
| Diğer ölçütler | PR-AUC, F1 (makro), ağır hasar recall |
| Dengesizlik | `class_weight`; desteklemeyen modellerde `imblearn` Pipeline içinde, modelden hemen önce alt örnekleme |
| Karar eşiği | Kat dışı tahminlerde seçilir, test kümesinde asla. Varsayılan kural: en yüksek F1 |
| Fark gerçek mi? | Düzeltilmiş eşli t-testi (Nadeau–Bengio). Berabereyse basit model seçilir |
| Test | Bir kez; skor bootstrap aralığı ve temel modelle birlikte verilir |

15 kat uzun sürerse üçünüz birlikte 5 kata inersiniz. Bir kişi tek başına kat sayısını değiştiremez; eşli karşılaştırma bozulur. Uzun çalıştırmadan önce tek katın süresini ölçün.

Öneride önce 174 bin satırlık dengeli set kurulacaktı. Değerlendirme ölçütleri dengelemeyi katların içinde istediği için bu değişti.

## `src/ortak.py` sözleşmesi

Herkesin defteri bu fonksiyonlara dayanır. İmzaları değiştirmeden önce üçünüz anlaşırsınız.

| Fonksiyon | Ne verir |
|---|---|
| `veri_yukle()` | İki CSV'yi birleştirir, `X, y` döndürür |
| `bol(X, y)` | `X_egitim, X_test, y_egitim, y_test` |
| `ayar_ornegi(X, y)` | Ayar araması için 60 bin satır |
| `on_isleme(aile)` | Öğrenilmemiş `ColumnTransformer`. `"dogrusal"`: ölçekleme, one-hot, hedef kodlama. `"agac"`: aynı, ölçekleme yok. İkisinde de önce yüksek korelasyonlu (\|r\| > 0,95) sayısal özniteliklerden biri atılır |
| `katlar()` | Ortak 5 × 3 kat |
| `degerlendir(model, X, y)` | 4 ölçüt için ÇD ortalama ± ss, kat skorları, eğitim skoru, süre |
| `secim_karsilastir(teknikler, X, y)` | 10 teknik tablosu için ortak ölçüm |
| `esik_sec(model, X, y)` | Kat dışı tahminlerden karar eşiği |
| `esli_test(a, b)` | Aynı katlarda iki model için düzeltilmiş p değeri |

Lojistik regresyon, k-NN, Naive Bayes ve K-Means `"dogrusal"`; ağaçlar ve ağaç toplulukları `"agac"` kullanır. Yumuşak oylama, içinde k-NN ve lojistik regresyon olduğu için `"dogrusal"` kullanır.

**Hedef kodlama tuzağı:** `TargetEncoder` yalnızca Pipeline içinde kullanılır. Elle `fit(X).transform(X)` yazılırsa nadir bölge kodları kendi sonucunu sızdırır.

## Kişisel yollar

| | Muhammet Emin | Emin Akif | Emre |
|---|---|---|---|
| Öznitelik seçimi | Karşılıklı bilgi (filtre) | L1 lojistik + `SelectFromModel` (gömülü) | RFE (sarmalayıcı) |
| Kukla | DummyClassifier | DummyClassifier | DummyClassifier |
| Temel modeller | Lojistik regresyon, Naive Bayes | Lojistik regresyon, karar ağacı | Lojistik regresyon, k-NN |
| Topluluk modelleri | AdaBoost, HistGradientBoosting | Rastgele orman, Extra Trees | XGBoost, yumuşak oylama |

- Herkes modellerini hem tüm özniteliklerle hem kendi alt kümesiyle çalıştırır.
- Seçim ne kadar kararlı? Her özniteliğin 15 katın kaçında seçildiği raporlanır.
- Ayarlanmış model ayarlanmış modelle karşılaştırılır. Varsayılan ayarlı sonuç ayrıca yazılır.
- Yorumlamada permütasyon önemi kullanılır. `feature_importances_` çok değerli özniteliklere (ör. bölge kodu) yanlıdır.

## 10 teknik karşılaştırması

Hoca canlı derste 3 kişilik gruptan en az 10 teknik istedi. Her üye kendi grubunu çalıştırır, sonuçlar tek tabloda toplanır.

| Grup | Sahip | Teknikler |
|---|---|---|
| Filtre | Muhammet Emin | Karşılıklı bilgi, ANOVA F, χ² (yalnızca one-hot ve ikili sütunlar), hedefle korelasyon |
| Gömülü | Emin Akif | L1, rastgele orman önemi, karar ağacı önemi |
| Sarmalayıcı | Emre | RFE, ileri seçim, geri eleme |

Aynı lojistik regresyon, aynı katlar, 60 bin satırlık ayar örneği. Tüm öznitelikler referanstır. Kaç tekniğin hangi özniteliği seçtiği sayılır; ortak set de kat içinde hesaplanıp denenir. Kural: özniteliği değerlendirebilen tekniklerin yarısından fazlası seçtiyse sete girer.

Öznitelik sayısı için üç defterde aynı kural: ayar örneğinde en iyi ROC-AUC'nin en fazla 0,005 altında kalan en küçük küme. Sayıyı bizim verdiğimiz tekniklerde tabloda k = 10 kullanılır; L1 sayısını ceza gücü belirler.

## Defter sonu tablosu

Üç kişisel defter de aynı tabloyla ve altında 3–4 cümle yorumla biter (kuklaya göre kazanç, eğitim ile ÇD farkı).

| Model | Öznitelik kümesi (sayı) | ROC-AUC (ÇD ort ± ss) | PR-AUC (ÇD ort ± ss) | F1 makro (ÇD ort ± ss) | Recall (ÇD ort ± ss) | Eğitim ROC-AUC | Test (son model) | Süre |
|---|---|---|---|---|---|---|---|---|

Test sütunu, test kümesi birlikte açılana kadar boş kalır. Her ölçütte en iyi değer işaretlenir.

## K-Means

- Destekleyici analizdir, küçük tutulur.
- k = 2–10 denenir. k, dirsek ve siluet yöntemiyle seçilir; siluet örneklemde hesaplanır.
- Hedef sütunu kümelemeye girmez. Kümeler sonradan ağır hasar oranıyla yorumlanır.

## İşler

Her işin ayrıntısı kendi GitHub Issue'sunda. İşi bitiren PR açıklamasına `Closes #numara` yazar, Issue kendiliğinden kapanır.

| No | İş | Sahip | Önce bitmesi gereken | Issue |
|---|---|---|---|---|
| 1 | Veriyi indir, satır sayısını ve sınıf oranını doğrula | Herkes | – | [#4](https://github.com/AkifErzurumlu/RiskRadar/issues/4) |
| 2 | `src/ortak.py` | Muhammet Emin | 1 | [#5](https://github.com/AkifErzurumlu/RiskRadar/issues/5) |
| 3 | EDA ve veri sözlüğü; her sütuna "tahmin anında biliniyor mu?" testi | Emin Akif | 1 | Taslağı hazır |
| 4 | `ortak.py` için sızıntı kontrolü ve inceleme | Emre | 2 | [#6](https://github.com/AkifErzurumlu/RiskRadar/issues/6) |
| 5 | Filtre yolu defteri | Muhammet Emin | 4 | [#7](https://github.com/AkifErzurumlu/RiskRadar/issues/7) |
| 6 | Gömülü yol defteri | Emin Akif | 3, 4 | [#8](https://github.com/AkifErzurumlu/RiskRadar/issues/8) |
| 7 | Sarmalayıcı yol defteri | Emre | 4 | [#9](https://github.com/AkifErzurumlu/RiskRadar/issues/9) |
| 8 | İlgili çalışmalar: 2–4 kaynak ve karşılaştırma tablosu | Emin Akif | – | Taslağı hazır |
| 9 | 10 teknik tablosu, ortak set ve "neden bu set" kararı | Emre toplar, herkes kendi grubunu çalıştırır | 4 | [#10](https://github.com/AkifErzurumlu/RiskRadar/issues/10) |
| 10 | K-Means risk profilleri | Emre | 4 | [#11](https://github.com/AkifErzurumlu/RiskRadar/issues/11) |
| 11 | Coğrafi kodsuz deneme ve bölge bazlı performans | Muhammet Emin | 5, 6, 7 | [#12](https://github.com/AkifErzurumlu/RiskRadar/issues/12) |
| 12 | Eşli testler, eşik seçimi, test kümesini bir kez açma, ekip tablosu | Birlikte | 5, 6, 7, 9 | [#13](https://github.com/AkifErzurumlu/RiskRadar/issues/13) |
| 13 | Hata analizi ve permütasyon önemi | Kazanan modelin sahibi | 12 | [#14](https://github.com/AkifErzurumlu/RiskRadar/issues/14) |
| 14 | Rapor | Emin Akif toplar, herkes kendi bölümünü yazar | 8–13 | [#15](https://github.com/AkifErzurumlu/RiskRadar/issues/15) |
| 15 | Video (en fazla 10 dakika) | Muhammet Emin ve Emin Akif toplar, herkes konuşur | 12 | [#16](https://github.com/AkifErzurumlu/RiskRadar/issues/16) |
| 16 | Temiz kurulumla baştan çalıştırma testi | Muhammet Emin | 12 | [#17](https://github.com/AkifErzurumlu/RiskRadar/issues/17) |
| 17 | GitHub ve ALMS yüklemesi | Her üye ayrı ayrı | 14, 15, 16 | [#18](https://github.com/AkifErzurumlu/RiskRadar/issues/18) |

## Yapılış sırası

Bir adım bitmeden sonrakine geçilmez. Aynı adımdaki işler aynı anda yapılır.

| Adım | Muhammet Emin | Emin Akif | Emre |
|---|---|---|---|
| 1 | Veriyi indir [#4](https://github.com/AkifErzurumlu/RiskRadar/issues/4) | Rapor 1–5. bölümler | Veriyi indir [#4](https://github.com/AkifErzurumlu/RiskRadar/issues/4) |
| 2 | `src/ortak.py` [#5](https://github.com/AkifErzurumlu/RiskRadar/issues/5) | Rapor 1–5. bölümler | Kurulumu bitir, RFE ve K-Means'e hazırlan |
| 3 | Bulunan hataları düzelt | Rapor 1–5. bölümler | `ortak.py` sızıntı kontrolü [#6](https://github.com/AkifErzurumlu/RiskRadar/issues/6) |
| 4 | Filtre defteri [#7](https://github.com/AkifErzurumlu/RiskRadar/issues/7) ve filtre teknikleri [#10](https://github.com/AkifErzurumlu/RiskRadar/issues/10) | Gömülü defter [#8](https://github.com/AkifErzurumlu/RiskRadar/issues/8) ve gömülü teknikler [#10](https://github.com/AkifErzurumlu/RiskRadar/issues/10) | Sarmalayıcı defter [#9](https://github.com/AkifErzurumlu/RiskRadar/issues/9) ve sarmalayıcı teknikler [#10](https://github.com/AkifErzurumlu/RiskRadar/issues/10) |
| 5 | Coğrafi kodsuz deneme [#12](https://github.com/AkifErzurumlu/RiskRadar/issues/12) | Rapor 7. bölüm, kendi modelleri | 10 teknik tablosunu topla [#10](https://github.com/AkifErzurumlu/RiskRadar/issues/10), sonra K-Means [#11](https://github.com/AkifErzurumlu/RiskRadar/issues/11) |
| 6 | Birlikte: eşli testler, eşik, test kümesini bir kez açma [#13](https://github.com/AkifErzurumlu/RiskRadar/issues/13) | Birlikte [#13](https://github.com/AkifErzurumlu/RiskRadar/issues/13) | Birlikte [#13](https://github.com/AkifErzurumlu/RiskRadar/issues/13) |
| 7 | Temiz kurulum testi [#17](https://github.com/AkifErzurumlu/RiskRadar/issues/17) | Rapor bölümlerini toplamaya başla [#15](https://github.com/AkifErzurumlu/RiskRadar/issues/15) | Video planı [#16](https://github.com/AkifErzurumlu/RiskRadar/issues/16) |
| 8 | Kendi rapor bölümleri ve video kaydı, videoyu birleştir [#16](https://github.com/AkifErzurumlu/RiskRadar/issues/16) | Raporu bitir [#15](https://github.com/AkifErzurumlu/RiskRadar/issues/15), video kaydı, videoyu birleştir [#16](https://github.com/AkifErzurumlu/RiskRadar/issues/16) | Kendi rapor bölümleri ve video kaydı |
| 9 | Yükleme [#18](https://github.com/AkifErzurumlu/RiskRadar/issues/18) | Yükleme [#18](https://github.com/AkifErzurumlu/RiskRadar/issues/18) | Yükleme [#18](https://github.com/AkifErzurumlu/RiskRadar/issues/18) |

Hata analizi [#14](https://github.com/AkifErzurumlu/RiskRadar/issues/14) 7. adımda yapılır; sahibi 6. adımda kazanan modelin sahibidir.

## Test kümesini açma

1. Üç kişisel yol `main` dalına girmiş olur.
2. Kazanan ÇD skorları ve eşli testle seçilir. İstatistiksel olarak berabereyse daha basit ve hızlı olan alınır.
3. Her üyenin son modeli, ayarları ve eşiği yazılıp dondurulur.
4. Test bir kez çalıştırılır. Sonuç kötü çıksa da model değiştirilmez; raporda yorumlanır.

## Teslim listesi

Dosya adları boşluksuz ve Türkçe karaktersizdir. Yükleyen üyenin adı ve numarasıyla başlar: `AdSoyad_OgrenciNo_RiskRadar_FET445_...`

- [ ] Rapor: `..._ProjectReport.pdf`. Hocanın Word şablonu, IEEE kaynakça, üç üyenin katkı beyanı, kapakta YouTube ve GitHub bağlantıları
- [ ] Not defterleri: `..._1.ipynb`, `..._2.ipynb`. Yazan üyenin adıyla
- [ ] Video: `..._Presentation.mp4`. En fazla 10 dakika; YouTube'da herkese açık ya da liste dışı; GitHub'a konacaksa 100 MB altı ya da Git LFS
- [ ] Veri sözlüğü, README, `requirements.txt` ve Python dosyaları
- [ ] Hepsi tek ZIP olarak ALMS'de. ZIP'e ham veri konmaz
- [ ] Her üye ALMS'ye ayrı yükler. ALMS'ye yüklenmeyen değerlendirilmez

## Rapor bölümleri

Hocanın Word şablonu kullanılır. Kaynakça ve ekler hariç en fazla 10 sayfa: şablon 6–10 sayfa istiyor, ölçütlerdeki 15–20 ise üst sınır.

| Bölüm | İçerik | Yazan |
|---|---|---|
| 1–2 | Problem, başarı ölçütü, zaman çizelgesi ve sapmalar, roller | Emin Akif |
| 3 | İlgili çalışmalar | Emin Akif |
| 4–5 | Veri, etik ve yanlılık, EDA | Emin Akif |
| 6 | Veri hazırlığı, 10 teknik tablosu, seçilen set ve gerekçesi | Muhammet Emin + her üye kendi seçimi |
| 7 | Yöntemler, ayarlar, dengesizlik | Her üye kendi modelleri |
| 8 | Doğrulama protokolü, ölçütler, eşik | Muhammet Emin |
| 9 | Ekip tablosu, hata analizi (karışıklık matrisi), yorumlama | Emre + kazanan modelin sahibi |
| 10 | İşe yaramayanlar, sınırlılıklar, riskler | Emre |
| 11–12 | Ortam, depo, yeniden üretme, sonuç | Muhammet Emin |

Tabloda en iyi değer, fark katlar arası oynamadan büyükse kalın yazılır. Şablondaki yönlendirme ve kontrol sayfaları teslimden önce silinir.
