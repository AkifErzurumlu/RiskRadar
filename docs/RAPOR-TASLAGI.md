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
