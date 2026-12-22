# RiskRadar — Bir binanın depremde ağır hasar alacağını envanter bilgileriyle öngörebilir miyiz?

## 1. Problem Tanımı ve Motivasyon

### 1.1 Araştırma sorusu

Bir belediye bütün binaları aynı anda inceleyemiyorsa hangi binalara önce uzman göndermeli? Bu soruyu 2015 Nepal depremi üzerinden inceliyoruz. Deprem öncesinde bilinebilecek yapı ve konum bilgileriyle ağır hasar gören binaların risk sıralamasında ne kadar öne çıktığını ölçeceğiz. Tek bir depremden öğrenilen sıralama, başka bir şehirde kullanılmadan önce yerel verilerle doğrulanmalıdır.

### 1.2 Rota ve görev türü

Her bina için iki olası sonuç tanımladık. Geçmiş hasar etiketlerini bildiğimiz için denetimli ikili sınıflandırma kullanacağız.

### 1.3 Hedef değişken

Pozitif sınıf ağır hasardır (`damage_grade = 3`, `agir_hasar = 1`). Düşük ve orta hasarı tek sınıfta topladık (`agir_hasar = 0`). Bu gruptaki binalar da hasar görmüş olabilir.

### 1.4 Başarı ölçütleri

Hedefimiz, son testte en az 0,80 ROC-AUC elde ederek sabit puan veren kukla modelin 0,50 düzeyini aşmak. Ağır hasarlı binaların ne kadarını yakaladığımızı duyarlılıkla takip edeceğiz. PR-AUC ve makro F1 değerlerini de raporlayacağız.

## 2. Proje Yönetimi

### 2.1 Zaman çizelgesi

| Aşama | Sorumlu | Durum |
|---|---|---|
| Keşifsel analiz, veri sözlüğü ve ilgili çalışmalar | Emin Akif | 19 Aralık 2026'da taslaklar depoya eklendi |
| İş sırası ve teslim planı | Ekip | 20 Aralık 2026'da güncellendi |
| Ortak veri hazırlığı ve sızıntı kontrolü | Muhammet Emin ve Emre | Modelleme öncesinde tamamlanacak |
| Üç modelleme yolu ve 10 seçim tekniği | Ekip | Ortak kod incelendikten sonra |
| Karşılaştırma, tek seferlik test ve teslim | Ekip | Modeller ve karar eşikleri kesinleştikten sonra |

İlk öneride yaklaşık 174 bin kayıtlık dengeli bir veri kümesi oluşturmayı planlamıştık. Doğrulama verisindeki doğal sınıf oranını korumak için tüm kayıtları kullanmaya, dengelemeyi yalnızca her katın eğitim bölümünde yapmaya karar verdik.

### 2.2 Roller ve sorumluluklar

| Üye | Planlanan katkı |
|---|---|
| Muhammet Emin Çapan | Ortak kod, filtre yöntemleri, Naive Bayes ve artırma modelleri, coğrafi kodsuz deney, rapor 6, 8 ve 11–12 |
| Emin Akif Erzurumlu | Veri analizi, gömülü seçim, karar ağacı, rastgele orman ve Extra Trees, rapor 1–5 ve raporun birleştirilmesi |
| Emre Özkaya | Sızıntı kontrolü, sarmalayıcı seçim, k-NN, yumuşak oylama, K-Means, rapor 9–10 ve video montajı |

Her üye kukla model ve lojistik regresyonu da çalıştıracak, kendi yöntemini yazacak ve videoda anlatacak. Son değerlendirmeyi birlikte yapacağız.

### 2.3 Teslimler

Depoda README, veri indirme yönergesi, veri sözlüğü, paket listesi ve keşifsel analiz defteri bulunuyor. Teslimde Python dosyaları, model defterleri, PDF rapor, MP4 sunum ve YouTube bağlantısı da yer alacak. Her üye ham veri içermeyen ZIP dosyasını ALMS'ye ayrı yükleyecek.

## 3. İlgili Çalışmalar

[İlgili çalışmalar ve karşılaştırma tablosu](ILGILI-CALISMALAR.md)

## 4. Veri Tanımı

### 4.1 Veri seti ve kaynağı

Kathmandu Living Labs ve Nepal Merkezi İstatistik Bürosu, 2015 Gorkha depreminden sonra saha anketleriyle veri topladı. Çalışmada [DrivenData üzerinden yayımlanan Richter’s Predictor](https://www.drivendata.org/competitions/57/nepal-earthquake/) yarışmasının etiketli eğitim verisini kullandık.

### 4.2 Boyut ve şema

260.601 binanın her biri için 38 öznitelik, bir bina kimliği ve bir hasar etiketi bulunuyor. [Veri sözlüğü](VERI-SOZLUGU.md) tüm sütunları açıklıyor.

| Örnek öznitelik | Tür ve birim | Anlamı |
|---|---|---|
| `count_floors_pre_eq` | Tam sayı, 1–9 kat | Deprem öncesi kat sayısı |
| `age` | Yıl, 0–200 ve 995 | Bina yaşı, 995 ayrıca incelendi |
| `foundation_type` | Kategorik, 5 kod | Temel türü |
| `geo_level_1_id` | Kategorik, 31 kod | En geniş coğrafi bölge |
| `has_superstructure_timber` | İkili, 0 veya 1 | Taşıyıcı sistemde ahşap kullanımı |

### 4.3 Veriye erişim

Yarışmaya katılan her üye [indirme adımlarını](../data/README.md) izleyerek iki CSV dosyasını kendi bilgisayarında saklar. Yarışma koşulları gereği ham dosyaları yeniden dağıtmıyoruz. Bina kimliğini yalnızca iki tabloyu eşleştirmek için kullandık.

### 4.4 Etik, gizlilik ve yanlılık

Bölge kodları ile aile sayısı birlikte ele alındığında küçük gruplar ayırt edilebilir. Bu nedenle yalnızca toplu bulguları paylaşıyoruz. Bireysel onamın kapsamını veri dosyalarından doğrulayamadık. Az sayıda binayla temsil edilen bölgelerde hata oranları oynayabilir. Bu bölgelerdeki ağır hasarlı binaların gözden kaçıp kaçmadığını bölge bazında inceleyeceğiz.

## 5. Keşifsel Veri Analizi

### 5.1 Veri kalitesi

İki dosyadaki bina kimlikleri bire bir eşleşti. Boş hücre bulmadık. Farklı kimliklere sahip binalar aynı özellikleri taşıyabildiği için bu kayıtları koruduk. Tüm veride 1.390 binanın yaşı 995 olarak kaydedilmiş. Eğitim bölümünde 200 ile 995 arasında değer bulunmaması özel bir kod olabileceğini düşündürüyor. Veri sayfası kodun anlamını açıklamıyor. Bu değeri gerçek yaş saymadık: `yas_bilinmiyor` adlı ikili bir sütun ekledik ve boş bıraktığımız yaşı eğitim katının medyanıyla doldurduk. Medyan Pipeline içinde öğreniliyor.

Hasar etiketini girdilerden çıkardık. Anket depremden sonra yapıldığı için aile sayısının ve ikincil kullanım bilgilerinin deprem öncesini yansıtıp yansıtmadığı belirsiz.

### 5.2 Dağılımlar ve sınıf dengesi

| Hasar | Bina sayısı |
|---|---:|
| Düşük | 25.124 |
| Orta | 148.259 |
| Ağır | 87.218 |

Ağır hasarlı binalar toplamın %33,47'sini oluşturuyor. Her binayı diğer sınıfa atayan bir kural yaklaşık %66,53 doğruluğa ulaşırken ağır hasarlı binaların tamamını kaçırır. Bu nedenle doğruluk tek başına yetersizdir.

### 5.3 Hedefle ilişkiler

İlişkileri incelemeden önce sınıf oranlarını koruyarak verinin %20'sini ayırdık. Eğitim bölümünde üç katlı binalarda ağır hasar oranı yaklaşık %44'e çıkıyor ve daha fazla katı olanlarda düşüyor. Bu örüntü, ağaç modellerini lojistik regresyonla karşılaştırmak için bir gerekçe sunuyor. Malzeme ve konum da değişebildiğinden bu farkı tek başına kat sayısına bağlayamayız.

Yüksek korelasyonlu (|r| > 0,95) sayısal sütunlardan birini atmayı planlamıştık, ancak gerekmedi. Eğitim bölümünde en yüksek ilişki kat sayısı ile yükseklik arasında ve yaklaşık 0,77.

### 5.4 Temel görselleştirmeler

![Eğitim verisinde sayısal özelliklerin dağılımları](sekiller/dagilim.png)

**Şekil 1.** Yaş ve taban alanı sağa çarpık dağılıyor. Yaş grafiğinde 995 kodlu kayıtlar dışarıda bırakıldı.

![Eğitim verisinde bölgelere göre ağır hasar oranları](sekiller/bolge.png)

**Şekil 2.** Bölgesel ağır hasar oranları yaklaşık %9 ile %81 arasında değişiyor. Konumun bu depreme özgü etkisini araştırmak için modelleri coğrafi kodlar olmadan da karşılaştıracağız.

## 6. Veri Hazırlığı ve Öznitelik Seçimi

### 6.1 Veri hazırlığı

Bütün modeller aynı hazırlık adımlarından geçti. Adımlar Pipeline içinde olduğu için her katta yalnızca o katın eğitim bölümünden öğreniliyor (8.1).

| Sütunlar | Yapılan işlem |
|---|---|
| 5 sayısal sütun | Boş yaşlar medyanla dolduruldu. Doğrusal ve uzaklık tabanlı modellerde ölçeklendi, ağaçlarda ölçeklenmedi. |
| 23 adet 0/1 sütun | Olduğu gibi bırakıldı. Biri, yaşın bilinmediğini gösteren `yas_bilinmiyor`. |
| 8 kategorik sütun | One-hot kodlandı ve 38 sütuna dönüştü. |
| 3 bölge kodu | Hedef kodlandı: her kod, o bölgedeki ağır hasar oranına yaklaşan bir sayıya çevrildi. |

Sonuçta 39 sütundan 69 öznitelik elde ettik. Bölge kodlarında one-hot kullanmadık, çünkü üçüncü seviyede binlerce farklı kod var.

### 6.2 On tekniğin karşılaştırması

Üç aileden toplam on teknik denedik. Hepsini aynı koşulda ölçtük: 60 bin satırlık ayar örneği, aynı 15 kat ve aynı lojistik regresyon. Sayısını bizim belirlediğimiz tekniklerde 10 öznitelik tuttuk; L1'de sayıyı ceza gücü belirliyor.

| Aile | Teknik | Öznitelik | ROC-AUC | PR-AUC | Makro F1 | Duyarlılık | ROC-AUC farkı |
|---|---|---|---|---|---|---|---|
| – | Tüm öznitelikler | 69 | 0,847 ± 0,003 | 0,765 | 0,757 | 0,739 | – |
| Filtre | Karşılıklı bilgi | 10 | 0,844 ± 0,003 | 0,760 | 0,754 | 0,733 | −0,0037 |
| Filtre | ANOVA F | 10 | 0,844 ± 0,003 | 0,760 | 0,754 | 0,733 | −0,0038 |
| Filtre | Hedefle korelasyon | 10 | 0,844 ± 0,003 | 0,760 | 0,754 | 0,733 | −0,0038 |
| Filtre | χ² (yalnızca 0/1 sütunlar) | 10 | 0,612 ± 0,005 | 0,394 | 0,483 | 0,932 | −0,2359 |
| Gömülü | L1 lojistik regresyon | 14,3 | 0,846 ± 0,003 | 0,763 | 0,756 | 0,738 | −0,0019 |
| Gömülü | Rastgele orman önemi | 10 | 0,844 ± 0,003 | 0,761 | 0,755 | 0,738 | −0,0034 |
| Gömülü | Karar ağacı önemi | 10 | 0,844 ± 0,003 | 0,761 | 0,754 | 0,735 | −0,0035 |
| Sarmalayıcı | RFE | 10 | 0,844 ± 0,003 | 0,760 | 0,755 | 0,732 | −0,0034 |
| Sarmalayıcı | İleri seçim | 10 | 0,845 ± 0,003 | 0,762 | 0,756 | 0,738 | −0,0025 |
| Sarmalayıcı | Geri eleme | 10 | 0,845 ± 0,003 | 0,762 | 0,755 | 0,736 | −0,0025 |
| Ekip | **Ortak set** | 9,6 | 0,844 ± 0,003 | 0,761 | 0,754 | 0,736 | −0,0031 |

Düzeltilmiş eşli t-testine göre bütün farklar anlamlı (p < 0,001), ama χ² dışındakiler kabul ettiğimiz 0,005 sınırının içinde. χ² yalnızca 0/1 sütunları puanlayabildiği için en bilgili sütunlar olan bölge kodlarını göremedi. Duyarlılığının yüksek olması da yanıltıcı: çoğu binaya "ağır hasar" diyor ve makro F1'i 0,483'te kalıyor.

### 6.3 Seçilen ortak set ve gerekçesi

Tek bir tekniğe bağlı kalmamak için oylama yaptık. Bir özniteliği, onu değerlendirebilen tekniklerin yarısından fazlası seçtiyse sete aldık. χ² yaşa ve bölge kodlarına oy veremediği için bu sütunlarda dokuz tekniğin en az beşini, 0/1 sütunlarda on tekniğin en az altısını aradık. Bir teknik, özniteliği 15 katın en az 8'inde seçtiyse oyunu saydık.

| Öznitelik | Anlamı | Oy |
|---|---|---|
| `ground_floor_type` v | Zemin kat tipi | 10 / 10 |
| `geo_level_1_id`, `geo_level_2_id`, `geo_level_3_id` | Üç seviyede konum | 9 / 9 |
| `has_superstructure_cement_mortar_brick` | Çimento harçlı tuğla | 9 / 10 |
| `has_superstructure_mud_mortar_stone` | Çamur harçlı taş | 8 / 10 |
| `foundation_type` i | Temel tipi | 7 / 10 |
| `roof_type` x | Çatı tipi | 7 / 10 |
| `age` | Bina yaşı | 5 / 9 |

**Neden bu set?** Oylama her katta yeniden yapıldığında, 69 yerine ortalama 9,6 öznitelikle ROC-AUC yalnızca 0,003 düşüyor. Sekiz öznitelik en az yedi teknikten oy aldı, yani seçim tek bir yöntemin tercihi değil. Kalanlar bir mühendise de anlatılabilir: binanın yeri, yaşı, malzemesi, temeli, zemin katı ve çatısı.

Skoru ölçerken oylamayı her katın eğitim bölümünde yeniden yaptık. Dokuz öznitelik 15 katın hepsinde sete girdi. `foundation_type` r de 9 katta girdiği için tablodaki ortalama 9,6.

**Sınırlar.** Yaş sınırda girdi. İlk kuralımız (on tekniğin altısı) χ²'nin yaşa oy veremediğini hesaba katmıyordu; kuralı yeni skoru ölçmeden önce düzelttik. Karşılıklı bilgi, ANOVA F ve korelasyon neredeyse aynı öznitelikleri seçiyor, bu yüzden üç oyları birbirinden bağımsız değil. Geri elemenin yalnızca toplam kat sayıları elimizde olduğundan taban alanının bazı katlardaki oyu belirsiz. En çok sayıldığında ortalama 10,0 öznitelik ve −0,0029 fark çıkıyor, yani sonuç değişmiyor.

## 7. Modelleme

### 7.1 Gömülü yol: L1 ve ağaç modelleri (Emin Akif Erzurumlu)

**Neden bu modeller?** Lojistik regresyon yorumlaması kolay bir başlangıç noktası. Karar ağacı, eşik etkilerini ve değişkenlerin birlikte etkisini yakalayabiliyor. Rastgele orman ve Extra Trees çok sayıda ağacın tahminini birleştirerek tek ağacın kararsızlığını azaltıyor. Alt sınır olarak herkese aynı olasılığı veren kukla modeli kullandık.

**Öznitelik seçimi.** L1 cezası etkisi zayıf özniteliklerin katsayısını sıfıra indirir; böylece seçim modelin eğitimi sırasında yapılır. Ceza gücünü belirleyen `C` için altı değer denedik ve en iyi ROC-AUC'nin en fazla 0,005 altında kalan en küçük değeri aldık (`C = 0,005`). Tüm eğitim verisindeki 15 katta 69 öznitelikten ortalama 21,6'sı kaldı. Bunların 19'u her katta seçildi, 44 öznitelik ise hiç seçilmedi. Seçimin büyük kısmı bu yüzden kararlı.

**Ayarlar.** Ayarları 60 bin satırlık örnekte, tüm özniteliklerle ve 3 katlı çapraz doğrulamayla aradık. Aynı ayarları seçilen özniteliklerle de kullandık.

| Model | Denenen değerler | Seçilen |
|---|---|---|
| Lojistik regresyon | `C`: 0,01; 0,1; 1; 10 | `C` = 0,1 |
| Karar ağacı | Derinlik: 6, 10, 15, sınırsız; yaprakta en az örnek: 1, 20, 100, 300 | 15; 300 |
| Rastgele orman (200 ağaç) | Yaprakta en az örnek: 1, 2, 5, 20; bölünmede öznitelik: karekök, 0,3 | 5; karekök |
| Extra Trees (200 ağaç) | Rastgele ormanla aynı | 20; 0,3 |

**Sınıf dengesizliği.** Ağır hasarlı binalar verinin üçte biri olduğu için dört modelde de `class_weight="balanced"` kullandık. Satır silmedik ya da çoğaltmadık.

**Sonuçlar.** Ayarlı modelleri 208.480 satırlık eğitim verisinde aynı 15 katla (5 kat × 3 tekrar) ölçtük. Ön işleme, seçim ve model her katta yalnızca o katın eğitim bölümünden öğrendi. Değerler ortalama ± standart sapmadır.

| Model | Öznitelik | ROC-AUC | PR-AUC | Makro F1 | Duyarlılık | Eğitim ROC-AUC |
|---|---|---|---|---|---|---|
| Kukla | – | 0,500 ± 0,000 | 0,335 ± 0,000 | 0,400 ± 0,000 | 0,000 ± 0,000 | 0,500 |
| Lojistik regresyon | 69 | 0,858 ± 0,002 | 0,782 ± 0,003 | 0,768 ± 0,002 | 0,746 ± 0,003 | 0,882 |
| Lojistik regresyon | 21,6 (L1) | 0,858 ± 0,002 | 0,781 ± 0,003 | 0,768 ± 0,002 | 0,746 ± 0,004 | 0,882 |
| Karar ağacı | 69 | 0,853 ± 0,002 | 0,775 ± 0,003 | 0,763 ± 0,003 | 0,745 ± 0,004 | 0,878 |
| Karar ağacı | 21,6 (L1) | 0,853 ± 0,002 | 0,775 ± 0,003 | 0,763 ± 0,003 | 0,745 ± 0,005 | 0,878 |
| Rastgele orman | 69 | 0,866 ± 0,002 | 0,793 ± 0,003 | 0,775 ± 0,003 | 0,745 ± 0,003 | 0,910 |
| Rastgele orman | 21,6 (L1) | 0,865 ± 0,002 | 0,791 ± 0,003 | 0,775 ± 0,003 | 0,741 ± 0,004 | 0,909 |
| Extra Trees | 69 | 0,864 ± 0,002 | 0,791 ± 0,002 | 0,772 ± 0,003 | 0,748 ± 0,004 | 0,896 |
| Extra Trees | 21,6 (L1) | 0,862 ± 0,002 | 0,788 ± 0,003 | 0,770 ± 0,003 | 0,749 ± 0,004 | 0,890 |

En yüksek ROC-AUC'yi 0,866 ile rastgele orman verdi. Lojistik regresyonun yalnızca 0,008 geride kalması, bilginin büyük bölümünün basit bir modelle de yakalanabildiğini gösteriyor. Rastgele ormanın eğitim skoru doğrulama skorundan 0,044 yüksek; bu, dört model içindeki en büyük fark.

**Daha az öznitelik yeterli mi?** Büyük ölçüde evet. Seçimden sonra ROC-AUC lojistik regresyonda 0,0005, rastgele ormanda 0,0011, Extra Trees'te 0,0014 düştü. Düzeltilmiş eşli t-testinde bu üç fark anlamlı (p ≤ 0,001) ama pratikte küçük. Karar ağacında anlamlı bir fark bulmadık (p = 0,899).

**Ayar ne kazandırdı?** Aynı katlarda scikit-learn'ün varsayılan ayarlarını da ölçtük. ROC-AUC karar ağacında 0,696'dan 0,853'e, Extra Trees'te 0,851'den 0,864'e, rastgele ormanda 0,860'tan 0,866'ya çıktı. Lojistik regresyonda ROC-AUC değişmedi (p = 0,718), duyarlılık ise 0,614'ten 0,746'ya yükseldi. Varsayılan modellerde sınıf ağırlığı olmadığı için kazancın tamamını ayar aramasına bağlayamayız.

**Sınırlar.** Ayar örneği eğitim verisinin içinden geldiği için çapraz doğrulama skorları biraz iyimser olabilir. Bu bölümde test kümesi kullanılmadı; kesin sonuç test adımında verilecek.

### 7.2 Filtre yolu: karşılıklı bilgi ve topluluk modelleri (Muhammet Emin Çapan)

**Neden bu modeller?** Lojistik regresyon üç yolda da var, bu yüzden ortak başlangıç noktamız. Naive Bayes'i çok hızlı ve basit olduğu için denedik; özniteliklerin birbirinden bağımsız olduğunu varsayıyor. AdaBoost küçük ağaçları sırayla kuruyor ve her adımda önceki yanlışlara daha çok ağırlık veriyor. HistGradientBoosting de ağaçları sırayla ekliyor, ama sayısal değerleri aralıklara böldüğü için 200 binden fazla satırda bile hızlı. Alt sınır olarak yine kukla modeli kullandık.

**Öznitelik seçimi.** Karşılıklı bilgi, bir özniteliğin hedef hakkında ne kadar bilgi taşıdığını ölçüyor ve doğrusal olmayan ilişkileri de görebiliyor. Seçimi `SelectKBest` ile Pipeline içinde, her katta yeniden yaptık. Tam eğitim katında bu hesap kat başına yaklaşık 40 saniye sürdü. Bu yüzden her katın kendi eğitim kısmından rastgele 20 bin satır alıp hesabı onda yaptık; örnek kat içinden geldiği için sızıntı olmuyor. Öznitelik sayısını ortak kuralla seçtik: en iyi ROC-AUC'nin en fazla 0,005 altında kalan en küçük küme. Ayar örneğinde 10 öznitelik 0,841, 69 öznitelik 0,845 verdi, biz de 10'da kaldık. Seçim büyük ölçüde kararlı: 60 bin satırlık ayar örneğinde 9 öznitelik 15 katın hepsinde seçildi. Bunlar üç bölge kodu, iki malzeme sütunu (`has_superstructure_mud_mortar_stone`, `has_superstructure_cement_mortar_brick`), `foundation_type` i ve r, `roof_type` x ve `ground_floor_type` v. Yalnızca onuncu sıra değişti: 12 katta `ground_floor_type` f, 2 katta kat sayısı, 1 katta alan.

**Ayarlar.** Ayarları 60 bin satırlık örnekte, 3 katlı çapraz doğrulamayla, tüm öznitelikler ve 10 öznitelik için ayrı ayrı aradık.

| Model | Denenen değerler | Seçilen (tümü / 10 öznitelik) |
|---|---|---|
| Lojistik regresyon | `C`: 0,01; 0,1; 1; 10 | 0,1 / 10 |
| Naive Bayes | `var_smoothing`: 10⁻⁹; 10⁻⁶; 10⁻³; 0,1 | 0,1 / 0,1 |
| AdaBoost | Ağaç sayısı: 50, 200; öğrenme oranı: 0,5; 1 | 200 ve 1 / 200 ve 1 |
| HistGradientBoosting | Öğrenme oranı: 0,05; 0,1; yaprak sayısı: 31, 63; yaprakta en az örnek: 20, 100 | 0,05, 63, 20 / 0,05, 31, 20 |

**Sınıf dengesizliği.** Lojistik regresyon ve HistGradientBoosting'de `class_weight="balanced"` kullandık. AdaBoost'ta bu seçenek yok; onda `imblearn` Pipeline içinde, modelden hemen önce rastgele alt örnekleme yaptık. Naive Bayes'te de sınıf ağırlığı yok, ama alt örneklemeyi bilerek eklemedik. Aynı 15 katta denedik: 69 öznitelikle ROC-AUC 0,814'te kaldı (p = 0,77), duyarlılık 0,927'den 0,946'ya çıktı, makro F1 ise 0,530'dan 0,502'ye düştü. Yani alt örnekleme binaların sırasını değiştirmiyor, modeli yalnızca daha çok "ağır hasar" demeye itiyor.

**Sonuçlar.** Ayarlı modelleri 208.480 satırlık eğitim verisinde aynı 15 katla (5 kat × 3 tekrar) ölçtük. Değerler ortalama ± standart sapmadır.

| Model | Öznitelik | ROC-AUC | PR-AUC | Makro F1 | Duyarlılık | Eğitim ROC-AUC |
|---|---|---|---|---|---|---|
| Kukla | – | 0,500 ± 0,000 | 0,335 ± 0,000 | 0,400 ± 0,000 | 0,000 ± 0,000 | 0,500 |
| Lojistik regresyon | 69 | 0,858 ± 0,002 | 0,782 ± 0,003 | 0,768 ± 0,002 | 0,746 ± 0,003 | 0,882 |
| Lojistik regresyon | 10 (KB) | 0,854 ± 0,002 | 0,778 ± 0,003 | 0,766 ± 0,002 | 0,742 ± 0,004 | 0,879 |
| Naive Bayes | 69 | 0,814 ± 0,003 | 0,733 ± 0,003 | 0,530 ± 0,003 | 0,927 ± 0,002 | 0,827 |
| Naive Bayes | 10 (KB) | 0,832 ± 0,004 | 0,757 ± 0,003 | 0,595 ± 0,068 | 0,894 ± 0,045 | 0,848 |
| AdaBoost | 69 | 0,857 ± 0,002 | 0,779 ± 0,003 | 0,766 ± 0,003 | 0,751 ± 0,005 | 0,880 |
| AdaBoost | 10 (KB) | 0,854 ± 0,002 | 0,774 ± 0,003 | 0,763 ± 0,003 | 0,751 ± 0,006 | 0,877 |
| HistGradientBoosting | 69 | 0,863 ± 0,002 | 0,789 ± 0,003 | 0,771 ± 0,002 | 0,753 ± 0,004 | 0,889 |
| HistGradientBoosting | 10 (KB) | 0,858 ± 0,002 | 0,782 ± 0,003 | 0,766 ± 0,003 | 0,751 ± 0,006 | 0,881 |

KB: karşılıklı bilgi.

En yüksek ROC-AUC'yi 0,863 ile HistGradientBoosting verdi. Eğitim skoru doğrulama skorundan yalnızca 0,026 yüksek, yani belirgin bir ezber görmüyoruz. Lojistik regresyon da 0,005 geriden geliyor. Naive Bayes ilk bakışta yanıltıcı: duyarlılığı en yüksek (0,927), ama bunu 0,5 eşiğinde binaların çoğuna "ağır hasar" diyerek elde ediyor; makro F1'inin 0,530'da kalması bundan. Bu model kullanılacaksa eşiği 8.3'teki kurala göre ayrıca seçilmeli.

**Daha az öznitelik yeterli mi?** Büyük ölçüde evet. 69 yerine 10 öznitelik kullanınca ROC-AUC lojistik regresyonda 0,0036, AdaBoost'ta 0,0030, HistGradientBoosting'de 0,0056 düştü. Düzeltilmiş eşli t-testine göre bu farklar gerçek (p < 0,001), ama pratikte küçük. HistGradientBoosting'in kaybı 0,005 sınırını biraz aşıyor, bu yüzden bu modelde 69 özniteliği tutmak daha doğru. Naive Bayes ise tersine 0,018 kazandı. Bunu bağımsızlık varsayımına bağlıyoruz: 69 öznitelikte aynı bilgiyi taşıyan çok sayıda sütun var ve model bunları ayrı kanıtlar gibi sayıyor.

**Ayar ne kazandırdı?** En çok Naive Bayes'e yaradı: ayar örneğinde (3 kat, tüm öznitelikler) ROC-AUC 0,774'ten 0,802'ye çıktı. AdaBoost 0,838'den 0,842'ye, HistGradientBoosting 0,8476'dan 0,8485'e çıktı, lojistik regresyon 0,845'te kaldı. Varsayılan ayarları tüm eğitim verisinde ayrıca ölçmedik, bu yüzden bu sayılar yalnızca ayar örneği için geçerli.

**Sınırlar.** Ayar örneğini eğitim verisinin içinden aldığımız için çapraz doğrulama skorları biraz iyimser olabilir. Bu bölümde test kümesini kullanmadık.

### 7.3 Sarmalayıcı yol: RFE, k-NN, XGBoost ve yumuşak oylama (Emre Özkaya)

**Neden bu modeller?** Lojistik regresyon üç yolda da ortak başlangıç noktamız. k-NN hiçbir denklem öğrenmiyor, bir binayı kendisine en çok benzeyen binalara bakarak sınıflandırıyor; bu yüzden diğerlerinden farklı bir bakış getiriyor. XGBoost ağaçları sırayla kuruyor ve her yeni ağaç öncekilerin hatasını azaltmaya çalışıyor. Yumuşak oylama bu üç modelin olasılıklarının ortalamasını alıyor; farklı çalışan modellerin birbirinin hatasını kapatıp kapatmadığını görmek istedik. Alt sınır olarak yine kukla modeli kullandık.

**Öznitelik seçimi.** Sarmalayıcı yöntemler öznitelikleri tek tek değil, bir modelin içinde birlikte değerlendiriyor. RFE tüm özniteliklerle bir lojistik regresyon kuruyor, katsayısı en küçük olanı atıyor ve istenen sayıya inene kadar bunu tekrarlıyor. Öznitelik sayısını ortak kuralla seçtik: en iyi ROC-AUC'nin en fazla 0,005 altında kalan en küçük küme. Ayar örneğinde 5 öznitelik 0,8385, 10 öznitelik 0,8414, 69 öznitelik 0,8450 verdi, biz de 10'da kaldık. Ayar örneğinin tamamında seçilen 10 öznitelik şunlar: üç bölge kodu, iki malzeme sütunu (`has_superstructure_cement_mortar_brick`, `has_superstructure_cement_mortar_stone`), `foundation_type` i, `ground_floor_type` v, `plan_configuration` u, `roof_type` x ve `has_secondary_use`. Ayar örneğindeki 15 katta bunların 8'i her seferinde, `plan_configuration` u 14 katta seçildi. Kararsız olan yalnızca `has_secondary_use`: 5 katta seçildi.

**Neden RFE?** Aynı koşullarda (60 bin satır, 15 kat, 10 öznitelik) ileri seçimi ve geri elemeyi de ölçtük. ROC-AUC RFE'de 0,844, diğer ikisinde 0,845 oldu; süre ise RFE'de 117, ileri seçimde 214, geri elemede 11.189 saniye. RFE neredeyse aynı skoru çok daha ucuza verdiği için modellerde onu kullandık.

**Ayarlar.** Ayarları 60 bin satırlık örnekte, tüm özniteliklerle ve 3 katlı çapraz doğrulamayla aradık. Aynı ayarları RFE'nin seçtiği özniteliklerle de kullandık. Oylamayı ayrıca ayarlamadık; içindeki modeller kendi seçilen ayarlarıyla giriyor.

| Model | Denenen değerler | Seçilen |
|---|---|---|
| Lojistik regresyon | `C`: 0,01; 0,1; 1; 10 | 0,1 |
| k-NN | Komşu sayısı: 5, 25, 51, 101; ağırlık: eşit, uzaklığa göre | 101; uzaklığa göre |
| XGBoost | Ağaç sayısı: 100, 300; derinlik: 4, 6, 8; öğrenme oranı: 0,1; 0,3 | 300; 4; 0,1 |

**Sınıf dengesizliği.** Lojistik regresyonda `class_weight="balanced"`, XGBoost'ta bunun karşılığı olan `scale_pos_weight=2` kullandık, çünkü ağır hasarlı olmayan binalar ağır hasarlıların yaklaşık iki katı. k-NN'de sınıf ağırlığı yok; onda `imblearn` Pipeline içinde, modelden hemen önce rastgele alt örnekleme yaptık. Oylamada da her model kendi önlemini koruyor.

**Sonuçlar.** Ayarlı modelleri 208.480 satırlık eğitim verisinde aynı 15 katla (5 kat × 3 tekrar) ölçtük. Değerler ortalama ± standart sapmadır.

| Model | Öznitelik | ROC-AUC | PR-AUC | Makro F1 | Duyarlılık | Eğitim ROC-AUC |
|---|---|---|---|---|---|---|
| Kukla | – | 0,500 ± 0,000 | 0,335 ± 0,000 | 0,400 ± 0,000 | 0,000 ± 0,000 | 0,500 |
| Lojistik regresyon | 69 | 0,858 ± 0,002 | 0,782 ± 0,003 | 0,768 ± 0,002 | 0,746 ± 0,003 | 0,882 |
| Lojistik regresyon | 10 (RFE) | 0,855 ± 0,002 | 0,778 ± 0,003 | 0,766 ± 0,003 | 0,741 ± 0,004 | 0,880 |
| k-NN | 69 | 0,834 ± 0,002 | 0,745 ± 0,002 | 0,741 ± 0,003 | 0,748 ± 0,004 | 0,945 |
| k-NN | 10 (RFE) | 0,853 ± 0,002 | 0,775 ± 0,003 | 0,763 ± 0,003 | 0,749 ± 0,004 | 0,879 |
| XGBoost | 69 | 0,864 ± 0,002 | 0,790 ± 0,002 | 0,770 ± 0,002 | 0,760 ± 0,002 | 0,889 |
| XGBoost | 10 (RFE) | 0,857 ± 0,002 | 0,782 ± 0,003 | 0,765 ± 0,003 | 0,754 ± 0,004 | 0,880 |
| Yumuşak oylama | 69 | 0,861 ± 0,002 | 0,784 ± 0,002 | 0,770 ± 0,002 | 0,753 ± 0,003 | 0,917 |
| Yumuşak oylama | 10 (RFE) | 0,857 ± 0,002 | 0,782 ± 0,003 | 0,766 ± 0,002 | 0,748 ± 0,004 | 0,882 |

En yüksek ROC-AUC'yi 0,864 ile XGBoost verdi. Ağır hasarlı binaların yaklaşık %76'sını yakalıyor ve eğitim skoru doğrulama skorundan 0,025 yüksek. Yumuşak oylama 0,861'de kaldı, yani modelleri birleştirmek tek başına XGBoost'u geçmeye yetmedi. En büyük eğitim–doğrulama farkı 69 öznitelikli k-NN'de: 0,945'e karşı 0,834. Bunun bir nedeni uzaklığa göre ağırlık: model eğitim verisinde ölçülürken binanın kendisi de en yakın komşu olarak karşısına çıkabiliyor.

**Daha az öznitelik yeterli mi?** Modele göre değişiyor. 69 yerine 10 öznitelik kullanınca ROC-AUC lojistik regresyonda 0,0034, yumuşak oylamada 0,0032 düştü; ikisi de 0,005 sınırının altında. XGBoost'ta kayıp 0,0063 ile sınırı aştı, bu yüzden onda tüm öznitelikleri tercih ederiz. k-NN ise 0,019 kazandı ve eğitim–doğrulama farkı 0,111'den 0,026'ya indi. Olası neden, bilgi taşımayan sütunlar çıkınca benzer binaların daha doğru bulunması. Düzeltilmiş eşli t-testine göre dört fark da anlamlı (p < 0,001).

**Ayar ne kazandırdı?** Varsayılan ayarları da aynı 15 katta, sınıf dengesizliği önlemlerini koruyarak ölçtük; yani buradaki farklar yalnızca ayardan geliyor. k-NN 0,795'ten 0,834'e, yumuşak oylama 0,857'den 0,861'e çıktı (p < 0,001). Lojistik regresyonda (p = 0,76) ve XGBoost'ta (p = 0,07) anlamlı bir fark bulmadık.

**Sınırlar.** Ayar örneğini eğitim verisinin içinden aldığımız için çapraz doğrulama skorları biraz iyimser olabilir. RFE öznitelikleri katsayının büyüklüğüne göre eliyor, ama ön işlemede yalnızca 5 sayısal sütun ölçekleniyor; bu, sıralamayı etkilemiş olabilir. Örneğin `age` ileri seçim ve geri elemede her katta seçilirken RFE'de hiç seçilmedi. Ölçeklemenin etkisini ayrıca denemedik. Bu bölümde test kümesini kullanmadık.

## 8. Doğrulama Protokolü, Ölçütler ve Eşik

### 8.1 Protokol

Veriyi hedefe göre katmanlı olarak %80 eğitim (208.480 bina) ve %20 test (52.121 bina) diye böldük (`random_state=42`). Test kümesini bölmeden hemen sonra kenara ayırdık. Onu kazanan modeli ve eşiği dondurduktan sonra, üçümüzün onayıyla ve yalnızca bir kez açtık.

Ayarları, eğitim verisinden katmanlı aldığımız 60 bin satırda 3 katlı çapraz doğrulamayla aradık. Modelleri ise tüm eğitim verisinde aynı 15 katla (5 kat × 3 tekrar, katmanlı) karşılaştırdık. Üçümüz de katları, ön işlemeyi ve ölçütleri ortak koddan (`src/ortak.py`) aldığımız için skorlarımız doğrudan karşılaştırılabiliyor.

**Sızıntıya karşı önlemler.** Veriden bir şey öğrenen bütün adımlar (boş değer doldurma, ölçekleme, one-hot ve hedef kodlama, öznitelik seçimi, alt örnekleme) Pipeline içinde. Böylece her katta yalnızca o katın eğitim kısmından öğreniyorlar. En riskli adım bölge kodlarının hedef kodlaması, çünkü bir bina kendi sonucunu kodun içine taşıyabilir. Bunu önlemek için kodlamayı kendi içinde 5 katlı çapraz uydurmayla yaptık. Emre bunu ayrıca sınadı (ayar örneği, 3 kat): hedefi karıştırınca ROC-AUC 0,496'ya, yani yazı tura düzeyine indi. Aynı kodlamayı bilerek Pipeline dışında yapınca karışık hedefle bile 0,730 çıktı. Demek ki bu sınama sızıntıyı yakalayabiliyor ve ortak kodumuzda sızıntı bulmadı.

### 8.2 Ölçütler

| Ölçüt | Neden |
|---|---|
| ROC-AUC (birincil) | Eşikten bağımsız; modelin ağır hasarlı binaları ötekilerden ne kadar iyi sıraladığını ölçer. Kukla model 0,50 verir. |
| PR-AUC | Yalnızca ağır hasar sınıfına odaklanır. Kukla model sınıf oranını (0,335) verir. |
| Makro F1 | İki sınıfı eşit ağırlıkla değerlendirir; 0,5 eşiğinde hesaplanır. |
| Duyarlılık (ağır hasar) | Ağır hasarlı binaların kaçını yakaladığımızı gösterir; kaçırılan bina en pahalı hatadır. |
| Eğitim ROC-AUC | Doğrulama skoruyla farkı ezberi gösterir. |

Doğruluğu (accuracy) tek başına vermedik, çünkü her binaya "ağır hasar yok" diyen bir model bile %66,5 doğruluk alır.

**Fark gerçek mi?** İki modeli aynı katlarda ölçünce kat skorları birbirinden bağımsız olmuyor, çünkü katların eğitim kümeleri büyük ölçüde aynı binalardan oluşuyor. Normal t-testi bunu hesaba katmaz ve küçük farkları olduğundan daha kesin gösterir. Bu yüzden düzeltilmiş eşli t-testini (Nadeau ve Bengio, 2003) kullandık: t = d̄ / √((1/J + n_test/n_eğitim) · s²). Burada d̄ ve s² kat farklarının ortalaması ve varyansı, J = 15 kat sayısı, n_test/n_eğitim = 1/4. p > 0,05 çıkarsa iki modeli berabere sayıp basit olanı seçiyoruz.

### 8.3 Karar eşiği

Model bir olasılık veriyor; bunu "ağır hasar" kararına çevirmek için bir eşik gerekiyor. Eşiği test kümesinde seçersek test skoru artık tarafsız olmaz. Bu yüzden eğitim verisindeki kat dışı tahminleri kullanıyoruz: her binayı, o binayı hiç görmemiş bir model tahmin ediyor (5 kat, katmanlı). Sonra 0,05 ile 0,95 arasındaki eşikleri 0,01 adımla deneyip makro F1'i en yüksek yapanı alıyoruz; planda "en yüksek F1" diye geçen kural bu. Kazanan rastgele ormanda bu kural **0,58** eşiğini verdi.

| Eşik (kat dışı tahmin) | Makro F1 | Duyarlılık | Kesinlik |
|---|---|---|---|
| 0,50 | 0,774 | 0,744 | 0,675 |
| **0,58** | 0,781 | 0,681 | 0,727 |

Bunun bir bedeli var: 0,58, makro F1'i biraz artırırken duyarlılığı 0,062 düşürüyor. Kaçırılan binayı en pahalı hata saydığımız için sahada 0,50 ya da daha düşük bir eşik daha uygun olabilir. Yine de kuralı sonuçları görmeden önce koyduğumuz için değiştirmedik; testte iki eşiği de raporluyoruz.

**Kaynak.** Nadeau, C. ve Bengio, Y. (2003). Inference for the generalization error. *Machine Learning*, 52(3), 239–281. https://doi.org/10.1023/A:1024068626366

## 9. Sonuçlar, Hata Analizi ve Yorumlama

### 9.1 Ekip karşılaştırması

Her üyenin en yüksek ROC-AUC'yi veren modelini, ortak lojistik regresyonu ve kukla modeli aynı 15 katta karşılaştırdık. Hepsi 69 öznitelik kullanıyor.

| Model | Üye | ROC-AUC (ÇD) | Rastgele ormandan farkı | Eğitim ROC-AUC |
|---|---|---|---|---|
| **Rastgele orman** | Emin Akif | **0,866 ± 0,002** | – | 0,910 |
| XGBoost | Emre | 0,864 ± 0,002 | −0,0020 | 0,889 |
| HistGradientBoosting | Muhammet Emin | 0,863 ± 0,002 | −0,0025 | 0,889 |
| Lojistik regresyon | Ortak | 0,858 ± 0,002 | −0,0078 | 0,882 |
| Kukla | Ortak | 0,500 ± 0,000 | – | 0,500 |

Düzeltilmiş eşli t-testinde rastgele ormanın üç modele karşı farkı da anlamlı (p < 0,001). Berabere çıkan model olmadığı için kazanan rastgele orman. Farklar yine de küçük: lojistik regresyon yalnızca 0,008 geride.

### 9.2 Test sonucu

Modelleri ve eşikleri dondurup test kümesini bir kez açtık (52.121 bina). Köşeli parantez içindekiler, binaları 1000 kez yeniden örnekleyerek bulduğumuz %95 bootstrap aralığı.

| Model | Eşik | ROC-AUC | PR-AUC | Makro F1 | Duyarlılık |
|---|---|---|---|---|---|
| **Rastgele orman** | 0,58 | **0,870** [0,867; 0,873] | 0,797 | 0,783 | 0,689 |
| XGBoost | 0,59 | 0,868 [0,864; 0,871] | 0,793 | 0,780 | 0,698 |
| HistGradientBoosting | 0,59 | 0,867 [0,864; 0,871] | 0,792 | 0,781 | 0,693 |
| Lojistik regresyon | 0,59 | 0,861 [0,858; 0,864] | 0,784 | 0,776 | 0,685 |
| Kukla | 0,50 | 0,500 | 0,335 | 0,400 | 0,000 |

Rastgele orman 0,80 hedefini geçti. Test skoru çapraz doğrulama skoruna (0,866) çok yakın; bu, seçimlerimizin eğitim verisine aşırı uymadığını gösteriyor. Rastgele orman 0,50 eşiğiyle testte 0,756 duyarlılık ve 0,779 makro F1 veriyor.

### 9.3 Hata analizi

Testte rastgele ormanın karışıklık matrisi:

| | Tahmin: ağır değil | Tahmin: ağır |
|---|---|---|
| **Gerçek: ağır değil** | 30.136 | 4.541 (yanlış alarm) |
| **Gerçek: ağır** | 5.421 (kaçırılan) | 12.023 |

Hataların nerede toplandığını test kümesine yeniden bakmadan, eğitim verisindeki kat dışı tahminlerle inceledik. Hata oranları iki tarafta da benzer: duyarlılık 0,681 ve 0,689, yanlış alarm oranı 0,129 ve 0,131.

| Büyük bölgedeki ağır hasar oranı | Bölge | Bina | Duyarlılık | Yanlış alarm oranı | ROC-AUC |
|---|---|---|---|---|---|
| %15'ten az | 11 | 60.246 | 0,063 | 0,006 | 0,759 |
| %15–30 | 10 | 45.562 | 0,351 | 0,064 | 0,778 |
| %30–50 | 6 | 55.509 | 0,691 | 0,208 | 0,825 |
| %50'den çok | 4 | 47.163 | 0,922 | 0,506 | 0,848 |

**En önemli zayıflık bu.** Model, hasarın seyrek olduğu bölgelerde ağır hasarlı binaların çoğunu kaçırıyor; yaygın olduğu bölgelerde ise ağır hasarlı olmayanların yarısına "ağır" diyor. Kaçırılan binaların %59'u, hasar oranı %30'un altındaki bölgelerde. Benzer bir durum yapı tipinde de var: ağır hasarın seyrek olduğu (%5,5) çimento harçlı tuğla binalarda duyarlılık yalnızca 0,116.

Hataların çoğu kıl payı değil. Kaçırılan binaların yalnızca %25'inin olasılığı eşiğe 0,10'dan yakın. Yani eşiği biraz indirmek sorunun küçük bir kısmını çözer.

### 9.4 Model neye dayanıyor?

Bunu iki yoldan ölçtük ve ikisi de aynı yeri gösterdi: **konum**.

**Permütasyon önemi.** Bir bilgiyi binalar arasında karıştırıp ROC-AUC'nin ne kadar düştüğüne baktık. Üç bölge kodunu birlikte karıştırınca düşüş 0,298. Sonra yapı malzemesi (0,009), zemin kat tipi (0,005) ve yaş (0,004) geliyor. Kodları birlikte karıştırdık, çünkü tek tek karıştırınca model ötekilerden yararlanıyor ve konum olduğundan önemsiz görünüyor.

**Bölge kodları olmadan yeniden eğitme.**

| Model (ROC-AUC, 15 kat) | Tüm öznitelikler | Bölge kodları olmadan | Yalnızca bölge kodları |
|---|---|---|---|
| Rastgele orman | 0,866 | 0,722 | 0,833 |
| HistGradientBoosting | 0,863 | 0,716 | 0,841 |
| Lojistik regresyon | 0,858 | 0,682 | 0,839 |

Bölge kodları olmadan hiçbir model 0,80 hedefine ulaşmıyor. Yapısal bilgiler kuklanın açıkça üstünde ve bölge kodlarının üstüne 0,019–0,033 ekliyor. Bölge kodu büyük olasılıkla sarsıntının o yerdeki gücünü dolaylı olarak taşıyor; veride sarsıntı şiddeti olmadığı için bunu sınayamadık. İki yöntem de neden-sonuç göstermez.

### 9.5 Risk profilleri (K-Means)

Binaları hedefi ve bölge kodlarını kullanmadan, yalnızca yapısal özelliklerine göre kümeledik. Siluete göre 5 küme seçtik ve ağır hasar oranına sonradan baktık. Tüm eğitim binalarında oran %33,5.

| Küme | Profil | Binaların payı | Ağır hasar oranı |
|---|---|---|---|
| 1 | Yaygın tip: ortalama 2,2 kat, çoğu çamur harçlı taş | %61,4 | %34,9 |
| 2 | Tek katlı ve alçak | %15,2 | %26,7 |
| 3 | Eski (ortalama 54 yıl), yaklaşık 3 katlı | %12,9 | %40,5 |
| 4 | Geniş alanlı, çimento harçlı tuğla daha sık | %6,0 | %14,2 |
| 5 | Birden fazla ailenin yaşadığı binalar | %4,5 | %41,9 |

Kümeler iç içe geçiyor (siluet 0,187), bu yüzden onları kesin tipler değil, kaba profiller olarak okuyoruz.

## 10. İşe Yaramayanlar, Sınırlılıklar ve Riskler

### 10.1 İşe yaramayanlar

- **Yumuşak oylama:** Üç modeli birleştirmek 0,861 verdi, tek başına XGBoost'un (0,864) altında kaldı.
- **Naive Bayes'te alt örnekleme:** ROC-AUC 0,814'te kaldı, makro F1 0,530'dan 0,502'ye düştü.
- **69 öznitelikle k-NN:** 0,834'te kaldı. 10 öznitelikle 0,853'e çıktı.
- **χ² ile seçim:** Yalnızca 0/1 sütunları puanlayabildiği için bölge kodlarını göremedi ve 0,612'de kaldı.
- **Baştan dengelenmiş veri:** Öneride vardı, vazgeçtik (2.1). Dengelemeyi katların içine aldık.

### 10.2 Sınırlılıklar

- **Tek deprem.** Model 2015 depreminin hasar düzenini öğreniyor. Başka bir depremde ya da ülkede aynı başarıyı beklemiyoruz.
- **Görülmemiş bölge.** Katları ve test kümesini rastgele ayırdık; aynı bölgelerin binaları hem eğitimde hem testte var. Modelin hiç görmediği bir bölgedeki başarısını ölçmedik, daha düşük olmasını bekliyoruz.
- **Eksik bilgi.** Veride sarsıntı şiddeti ve merkeze uzaklık yok. Temel, çatı ve zemin tipleri harflerle gizlendiği için bu sonuçları mühendislik diline çeviremiyoruz.
- **Deprem sonrası anket.** Aile sayısı ve ikincil kullanım deprem öncesini yansıtmayabilir. Modelin bunlara az dayanması (permütasyonda düşüş en fazla 0,002) riski azaltıyor.
- **Tek eşik.** Bütün bölgelerde aynı eşiği kullandık. Bölgeye göre ayrı eşik denemedik.
- **Ayar araması.** Ayarları 60 bin binalık örnekte ve sınırlı sayıda seçenekle aradık. Daha geniş bir arama sıralamayı değiştirebilir, çünkü ilk üç model birbirine çok yakın.

### 10.3 Riskler

- **Yanlış güven.** Az hasarlı bölgelerde modelin "ağır değil" demesi binanın güvenli olduğu anlamına gelmez; oradaki ağır hasarlı binaların çoğunu kaçırıyor. Model, uzman incelemesinin yerine kullanılmamalı.
- **Adaletsiz öncelik.** Sıralama büyük ölçüde konuma dayandığı için yardım, geçmişte çok hasar gören bölgelere yığılabilir ve diğer bölgelerdeki riskli binalar geri planda kalabilir.
- **Hesap güvenilirliği.** Çalışma sırasında bir bilgisayarda bellek arızası bulduk. O bilgisayardaki sonuçları kullanmadık, ilgili defterleri başka bir bilgisayarda baştan çalıştırdık.

## 11. Ortam, Depo ve Yeniden Üretme

### 11.1 Ortam

Projeyi Python 3.11 ile geliştirdik. Paket sürümlerini `requirements.txt` dosyasında sabitledik; farklı bir sürüm skorları az da olsa değiştirebilir.

| Paket | Sürüm | Ne için |
|---|---|---|
| pandas, NumPy, SciPy | 3.1.2, 2.4.6, 1.17.1 | Veri işleme, istatistik testleri |
| scikit-learn | 1.9.1 | Ön işleme, modeller, çapraz doğrulama |
| imbalanced-learn | 0.14.2 | Pipeline içinde alt örnekleme |
| XGBoost | 3.2.0 | XGBoost modeli |
| Matplotlib, seaborn | 3.11.2, 0.13.2 | Grafikler |
| JupyterLab, nbconvert | 4.7.0, 7.18.0 | Defterler |

Ekran kartı gerekmiyor. En uzun iş sarmalayıcı defter (yaklaşık 7 saat, bunun 3 saati geri eleme); filtre defteri yaklaşık 20, coğrafi kodsuz deneme yaklaşık 30 dakika sürüyor.

### 11.2 Depo

Kod, defterler ve belgeler herkese açık: https://github.com/AkifErzurumlu/RiskRadar

| Yol | İçerik |
|---|---|
| `src/ortak.py` | Üç üyenin de kullandığı veri yükleme, bölme, ön işleme, katlar ve ölçütler |
| `src/ortak_set.py` | On teknik tablosu ve ortak öznitelik seti |
| `src/son_test.py` | Ekip karşılaştırması, eşikler ve tek seferlik test |
| `notebooks/` | Üyelerin defterleri, çıktılarıyla birlikte |
| `docs/` | Plan, veri sözlüğü ve rapor taslağı |

`main` dalına doğrudan yazmadık. Her iş ayrı bir dalda yapıldı, pull request ile girdi. Ortak kodu değiştiren işleri diğer üyeler de inceledi. Kod ve metin taslaklarında yapay zekâ araçlarından yararlandık; sonuçları çalıştırıp birbirimizinkini kontrol ettik.

### 11.3 Sonuçları yeniden üretmek

1. Depoyu indirip Python 3.11 ile sanal ortam kurmak ve `requirements.txt` dosyasını yüklemek. Komutlar README'de.
2. İki CSV dosyasını DrivenData'dan indirip `data/raw/` klasörüne koymak. Yarışma kuralları yeniden dağıtımı yasakladığı için veri depoda yok.
3. Defterleri README'deki sırayla çalıştırmak.

Rastgelelik içeren her adımda `random_state=42` kullandık. Bölme ve katlar ortak koddan geldiği için herkes aynı binalarla çalışıyor. Bazı ölçümleri farklı bilgisayarlarda yineledik (Naive Bayes'te alt örnekleme, rastgele ormanın 15 katlı skoru, karar eşiği ve hata analizi defteri); sonuçlar aynı çıktı.

**Temiz kurulum testi.** Depoyu boş bir klasöre indirip README adımlarıyla kurduk. Windows'ta yedi defterin hepsi hatasız çalıştı (toplam yaklaşık 7 saat). Tablolardaki bütün skorlar depodakiyle aynı çıktı. Süreler dışında yalnızca sarmalayıcı defterdeki eşli testlerde küçük farklar gördük: geri elemenin farkı −0,0025 yerine −0,0026 oldu, bazı t değerleri de biraz değişti. Hiçbir sonuç ya da karar değişmedi. Linux'ta denediğimiz keşifsel analiz ve K-Means defterleri de aynı çıktıyı verdi.

## 12. Sonuç

Sorumuz, bir binanın yalnızca envanter bilgilerine bakarak depremde ağır hasar alıp almayacağının öngörülüp öngörülemeyeceğiydi. Cevabımız: bu deprem ve bu bölgeler için büyük ölçüde evet, ama başarının çoğu binanın yapısından değil yerinden geliyor.

- **Model.** En iyi sonucu rastgele orman verdi: 15 katta 0,866 ± 0,002 ROC-AUC. Hedefimiz 0,80'di, kukla model 0,50'de kalıyor. XGBoost 0,0020, HistGradientBoosting 0,0025, lojistik regresyon 0,0078 geride. Farklar istatistiksel olarak anlamlı ama küçük; basit bir model de işin çoğunu yapıyor.
- **Test.** Bir kez açtığımız test kümesinde (52.121 bina) rastgele orman 0,870 ROC-AUC aldı (%95 aralık 0,867–0,873). Çapraz doğrulamadan düşük çıkmaması, modelin ezberlemediğini gösteriyor. 0,58 eşiğiyle makro F1 0,783, duyarlılık 0,689: 17.444 ağır hasarlı binanın 12.023'ünü yakaladı, 5.421'ini kaçırdı.
- **Daha az öznitelik.** Oylamayı her katta yeniden yapıp 69 yerine ortalama 9,6 öznitelik kullanınca, lojistik regresyonda ROC-AUC yalnızca 0,003 düşüyor.
- **Konum.** Bölge kodlarını çıkarınca rastgele ormanın ROC-AUC'si 0,866'dan 0,722'ye iniyor. Yalnızca üç bölge koduyla ise 0,833 alıyor. Model büyük ölçüde 2015 depreminin haritasını öğreniyor; başka bir depremde aynı başarıyı beklemiyoruz.
- **Bölgeler arası fark.** Model, hasarın yaygın olduğu bölgelerde ağır hasarlı binaların neredeyse hepsini yakalıyor, seyrek olduğu bölgelerde çoğunu kaçırıyor. HistGradientBoosting ile 0,5 eşiğinde duyarlılık bir bölgede 0,99, başka bir bölgede 0,06.

**Ne için kullanılabilir?** Model, 2015 depremindeki hasarın hangi bina özellikleri ve bölgelerle birlikte görüldüğünü özetliyor. Tek bir binanın güvenli olup olmadığına karar vermek için kullanılmamalı; bunun için bir mühendisin yerinde incelemesi gerekir.

**Bundan sonra.** En değerli ek veri, her binanın bulunduğu yerdeki sarsıntı şiddeti ve zemin türü olurdu. Böylece bölge kodunun dolaylı olarak taşıdığı bilgiyi doğrudan kullanıp modeli başka depremlerde sınayabilirdik. İkinci adım, modeli hiç görmediği bölgelerde ölçmek olurdu.
