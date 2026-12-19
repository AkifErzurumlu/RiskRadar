# 3. İlgili Çalışmalar

Raporun 3. bölümünün taslağı. Kaynak numaraları, rapor birleştirilirken metindeki ilk atıf sırasına göre yeniden verilecek.

## 3.1 Temel kaynaklar

**DrivenData kıyaslaması [1].** Kullandığımız veri setinin resmî başlangıç örneğidir. Altı özellik seçip rastgele orman kurar ve ayarları 5 katlı çapraz doğrulamayla arar. Bildirdiği 0,589 mikro F1 değeri modelin eğitildiği veride ölçülmüştür, yani modelin yeni binalardaki başarısını göstermez.

**Ghimire ve ark. [2].** Aynı depremin 762.106 binalık tam veri tabanını, sarsıntı şiddeti bilgisiyle birleştirir. Regresyon ve sınıflandırma modellerini %60 eğitim, %20 doğrulama ve %20 test bölmesiyle karşılaştırır; test kümesini en sona kadar kapalı tutar. En uygun model rastgele orman regresyonudur: üç hasar sınıfında ortalama doğruluk 0,68, yalnızca kat sayısı, yükseklik, alan ve yaşla 0,64.

**Li ve ark. [3].** DrivenData verisinin 214.839 satırlık bir sürümünü kullanır. KNN, XGBoost, CatBoost ve LightGBM modellerini %70 eğitim, %30 test bölmesiyle karşılaştırır ve LightGBM için 0,897 doğruluk bildirir. SHAP analizinde konum sütunları en önemli beş özelliğin üçünü oluşturur. Özellik tablosunda yaşın en büyük değeri 995 görünür; bunun özel bir kod olabileceği tartışılmaz.

**Göçer ve ark. [4].** Tam veri tabanında ve yalnızca betonarme binalarda GBM, XGBoost ve LightGBM dener. LightGBM'in üç sınıflı doğruluğu tüm binalarda 0,71'dir. Betonarme binalarda doğruluk ham veriyle 0,881, azınlık sınıfları çoğaltılınca 0,978 olarak bildirilir.

## 3.2 Karşılaştırma

| Çalışma | Veri (boyut) | Yöntemler | Metrik | Raporlanan sonuç |
|---|---|---|---|---|
| DrivenData, 2019 [1] | Richter's Predictor eğitim verisi, 6 özellik | Rastgele orman | Mikro F1 (3 sınıf) | 0,589, eğitim verisinde |
| Ghimire ve ark., 2022 [2] | Nepal 2015 tam veri tabanı, 762.106 bina | Doğrusal regresyon, SVR, gradyan artırma, rastgele orman | Doğruluk (3 sınıf) | 0,68; dört özellikle 0,64 |
| Li ve ark., 2023 [3] | DrivenData, 214.839 bina | KNN, XGBoost, CatBoost, LightGBM | Doğruluk (3 sınıf) | LightGBM 0,897; XGBoost 0,898 |
| Göçer ve ark., 2025 [4] | Tam veri tabanı, 762.094 bina; ayrıca betonarme alt kümesi | GBM, XGBoost, LightGBM | Doğruluk, F1 (3 ve 5 sınıf) | LightGBM: tüm binalar 0,71; betonarme ham 0,881, çoğaltılmış 0,978 |

Bu sayılar birbiriyle ve bizim sonuçlarımızla doğrudan karşılaştırılamaz. Veri boyutu, özellikler, sınıf tanımı ve test yöntemi farklıdır. Bizim hedefimiz iki sınıflı, birincil ölçütümüz ROC-AUC'dir.

## 3.3 Boşluk ve katkı

**Yüksek skorlar dikkatle okunmalı.** Göçer ve ark., çoğaltmanın yalnızca eğitim verisine uygulandığını yazar. Ancak çoğaltılmış veriyle verdikleri karışıklık matrisinde test kümesinde 92.092 orta hasarlı bina vardır (60.820 doğru, 31.272 yanlış). Verinin tamamında bu sınıftan 136.412 bina bulunduğu için %20'lik bir testte yaklaşık 27.000 bina beklenirdi. Bu, test kümesinin de çoğaltılmış olabileceğini düşündürür. Öyleyse aynı binanın kopyaları hem eğitimde hem testte yer alır ve skor olduğundan yüksek çıkar. Bu bizim çıkarımımızdır; yazarların kodu incelenmemiştir.

**Doğruluk tek başına yanıltır.** Aynı çalışmada betonarme binaların 24.530'u düşük hasarlıdır; bu, 27.962 binanın %87,7'sidir. Herkese "düşük hasar" diyen bir model de yaklaşık 0,877 doğruluk alır. Ham veride bildirilen 0,881 bunun ancak biraz üzerindedir.

**Projemizin farkı:**

1. **Sızıntısız dengeleme.** Örnekleme, kodlama ve öznitelik seçimi yalnızca eğitim katlarında yapılır. Test kümesi hiç dengelenmez ve bir kez açılır.
2. **Belirsizlik.** İncelediğimiz makalelerin ana karşılaştırmaları tek bir eğitim/test bölmesine dayanır. Biz 5 × 3 tekrarlı çapraz doğrulama yapıp farkları düzeltilmiş eşli t-testiyle sınarız.
3. **Öznitelik seçimi.** Filtre, gömülü ve sarmalayıcı gruplardan 10 teknik aynı koşullarda karşılaştırılır.
4. **Konuma bağımlılık.** Model coğrafi kodlar olmadan da kurulur. Böylece başarının ne kadarının yapı özelliklerinden, ne kadarının bölgeden geldiği görülür.
5. **Veri kalitesi.** `age = 995` değeri gerçek yaş sayılmaz, ayrı bir işaretle ele alınır.

Bu maddeler planımızı anlatır. Sonuçlar çıkınca yapılmayan madde varsa rapordan silinmelidir.

## Kaynakça (IEEE)

[1] C. Fitzpatrick, "Richter's Predictor - Benchmark," DrivenData Blog, 2019. [Çevrimiçi]. Erişim: https://blog.drivendata.org/blog/richters-predictor-benchmark

[2] S. Ghimire, P. Guéguen, S. Giffard-Roisin ve D. Schorlemmer, "Testing machine learning models for seismic damage prediction at a regional scale using building-damage dataset compiled after the 2015 Gorkha Nepal earthquake," *Earthquake Spectra*, cilt 38, sayı 4, ss. 2970–2993, 2022, doi: 10.1177/87552930221106495.

[3] Y. Li, C. Jia, H. Chen, H. Su, J. Chen ve D. Wang, "Machine Learning Assessment of Damage Grade for Post-Earthquake Buildings: A Three-Stage Approach Directly Handling Categorical Features," *Sustainability*, cilt 15, sayı 18, makale 13847, 2023, doi: 10.3390/su151813847.

[4] M. Göçer, H. Erdoğan, B. Öztürk ve S. B. Coşkun, "Seismic Damage Assessment of RC Structures After the 2015 Gorkha, Nepal, Earthquake Using Gradient Boosting Classifiers," *Buildings*, cilt 15, sayı 19, makale 3577, 2025, doi: 10.3390/buildings15193577.
