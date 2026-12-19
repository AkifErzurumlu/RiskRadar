# Geliştirme Planı

**Soru:** Bir binanın yapısal özelliklerine bakarak depremde ağır hasar alıp almayacağını tahmin edebilir miyiz?
**Hedef:** `agir_hasar` = 1 (`damage_grade` 3), 0 (`damage_grade` 1–2)
**Başarı ölçütü:** Test ROC-AUC en az 0,80 ve temel modelin (0,50) açıkça üzerinde

Tarihler 27 Aralık 2026 Pazar teslim hedefine göre (14. hafta). Hoca kesin tarihi henüz yazmadı; daha erken bir gün söylerse tablo öne çekilir.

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

Aynı lojistik regresyon, aynı katlar, 60 bin satırlık ayar örneği. Tüm öznitelikler referanstır. Kaç tekniğin hangi özniteliği seçtiği sayılır; çoğunluğun seçtiği ortak set de kat içinde hesaplanıp denenir.

## İşler

Her satır bir GitHub Issue olur.

| No | İş | Sahip | Önce bitmesi gereken | Son tarih |
|---|---|---|---|---|
| 1 | Veriyi indir, satır sayısını ve sınıf oranını doğrula | Herkes | – | 20 Aralık |
| 2 | `src/ortak.py` | Muhammet Emin | 1 | 21 Aralık |
| 3 | EDA ve veri sözlüğü; her sütuna "tahmin anında biliniyor mu?" testi | Emin Akif | 1 | 21 Aralık |
| 4 | `ortak.py` için sızıntı kontrolü ve inceleme | Emre | 2 | 21 Aralık |
| 5 | Filtre yolu defteri | Muhammet Emin | 4 | 24 Aralık |
| 6 | Gömülü yol defteri | Emin Akif | 3, 4 | 24 Aralık |
| 7 | Sarmalayıcı yol defteri | Emre | 4 | 24 Aralık |
| 8 | İlgili çalışmalar: 2–4 kaynak ve karşılaştırma tablosu | Emin Akif | – | 23 Aralık |
| 9 | 10 teknik tablosu, ortak set ve "neden bu set" kararı | Emre toplar, herkes kendi grubunu çalıştırır | 4 | 24 Aralık |
| 10 | K-Means risk profilleri | Emre | 4 | 24 Aralık |
| 11 | Coğrafi kodsuz deneme ve bölge bazlı performans | Muhammet Emin | 5, 6, 7 | 25 Aralık |
| 12 | Eşli testler, eşik seçimi, test kümesini bir kez açma, ekip tablosu | Birlikte | 5, 6, 7, 9 | 25 Aralık |
| 13 | Hata analizi ve permütasyon önemi | Kazanan modelin sahibi | 12 | 25 Aralık |
| 14 | Rapor | Emin Akif toplar, herkes kendi bölümünü yazar | 8–13 | 26 Aralık |
| 15 | Video (en fazla 10 dakika) | Emre toplar, herkes konuşur | 12 | 26 Aralık |
| 16 | Temiz kurulumla baştan çalıştırma testi | Muhammet Emin | 12 | 26 Aralık |
| 17 | GitHub ve ALMS yüklemesi | Her üye ayrı ayrı | 14, 15, 16 | 27 Aralık |

## Test kümesini açma

1. Üç kişisel yol `main` dalına girmiş olur.
2. Kazanan ÇD skorları ve eşli testle seçilir. İstatistiksel olarak berabereyse daha basit ve hızlı olan alınır.
3. Her üyenin son modeli, ayarları ve eşiği yazılıp dondurulur.
4. Test bir kez çalıştırılır. Sonuç kötü çıksa da model değiştirilmez; raporda yorumlanır.

## Rapor bölümleri

Hocanın Word şablonu kullanılır. Kaynakça ve ekler hariç en fazla 15–20 sayfa.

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
