# Video Planı

Sınır 10 dakika. Hedefimiz **9 dakika 30 saniye**; kalan 30 saniye taşma payı. Herkes kendi yaptığı işi anlatır ve toplam 3 dakika 10 saniye konuşur.

## Akış

| # | Zaman | Süre | Kim | Konu | Ekranda |
|---|---|---|---|---|---|
| 1 | 0:00–1:00 | 1:00 | Emin Akif | Soru, veri ve ilk bulgular | Keşif defteri, 8. bölüm: konum grafiği |
| 2 | 1:00–2:00 | 1:00 | Muhammet Emin | Ortak kod, Pipeline ve 15 kat | `src/ortak.py` |
| 3 | 2:00–2:45 | 0:45 | Emre | Sızıntı kontrolü | Final raporu 8.1 |
| 4 | 2:45–3:45 | 1:00 | Muhammet Emin | Filtre yolu | Filtre defteri, 4. bölüm: öznitelik sayısı grafiği |
| 5 | 3:45–4:20 | 0:35 | Emin Akif | Gömülü yol | Gömülü defter: seçim başarıyı düşürüyor mu grafiği |
| 6 | 4:20–5:40 | 1:20 | Emre | Sarmalayıcı yol | Sarmalayıcı defter, 5. ve 7.1 bölüm grafikleri |
| 7 | 5:40–6:15 | 0:35 | Emin Akif | On teknik ve ortak set | Final raporu, Tablo 1 |
| 8 | 6:15–7:15 | 1:00 | Emin Akif | Kazanan model, test ve hatalar | Hata analizi defteri, 2. ve 3.1 bölüm grafikleri |
| 9 | 7:15–8:00 | 0:45 | Muhammet Emin | Bölge kodları olmadan ne oluyor? | Coğrafi kodsuz defter, 4. bölüm grafiği |
| 10 | 8:00–8:45 | 0:45 | Emre | K-Means risk profilleri | K-Means defteri, 5. bölüm grafiği |
| 11 | 8:45–9:05 | 0:20 | Emre | Sınırlılıklar | Final raporu 10.2 |
| 12 | 9:05–9:30 | 0:25 | Muhammet Emin | Sonuç | Final raporu 12 |

## Ne söylenecek?

Bunlar okunacak metin değil, hatırlatma. Herkes kendi cümleleriyle anlatır.

**1. Soru ve veri (Emin Akif)**
- Belediye hangi binaya önce uzman göndermeli? 260.601 bina, 38 öznitelik; ağır hasar oranı %33,5.
- En belirgin fark bölgeler arasında: ağır hasar oranı yaklaşık %9 ile %81 arasında değişiyor.

**2. Ortak kod (Muhammet Emin)**
- %80 eğitim, %20 test. Herkes aynı 15 katı ve aynı ölçütleri kullandı.
- Ölçekleme, kodlama ve seçim Pipeline içinde. Neden: kat dışındaki binalardan bilgi sızmasın.

**3. Sızıntı kontrolü (Emre)**
- Hedefi karıştırdım; öğrenecek bir şey kalmayınca skor 0,496'ya, yani yazı turaya indi.
- Kodlamayı bilerek Pipeline dışında yapınca karışık hedefle bile 0,730 çıktı. Demek ki bu test sızıntıyı yakalayabiliyor.

**4. Filtre yolu (Muhammet Emin)**
- Karşılıklı bilgiyle 10 öznitelik seçildi. χ² bölge kodlarını göremediği için 0,612'de kaldı.
- Naive Bayes 10 öznitelikle 0,814'ten 0,832'ye çıktı. En iyi filtre yolu modeli HistGradientBoosting: 0,863.

**5. Gömülü yol (Emin Akif)**
- Model öğrenirken seçim de yapıyor: L1, karar ağacı ve rastgele orman önemi.
- Karar ağacı ayarla 0,696'dan 0,853'e çıktı. Rastgele orman 0,866 ile en iyi model oldu.

**6. Sarmalayıcı yol (Emre)**
- RFE her adımda modeli kurup en zayıf özniteliği atıyor. 10 öznitelikte durdum, çünkü kayıp 0,005 sınırının içinde.
- Geri eleme neredeyse aynı skoru verdi ama 11.189 saniye sürdü; RFE 117 saniye.
- k-NN 10 öznitelikle 0,834'ten 0,853'e çıktı. Olası neden: gereksiz sütunlar benzer binaları bulmayı zorlaştırıyordu.
- XGBoost 0,864 verdi. Yumuşak oylama 0,861'de kaldı, yani birleştirmek işe yaramadı.

**7. Ortak set (Emin Akif)**
- Tekniklerin yarısından fazlasının seçtiği 9 öznitelik: bölge kodları, yaş, malzeme, temel, zemin kat ve çatı.
- Oylamayı her katta yineleyince ortalama 9,6 öznitelikle kayıp yalnızca 0,003.

**8. Kazanan, test ve hatalar (Emin Akif)**
- Rastgele orman 15 katta 0,866, bir kez açılan testte 0,870. Hedef 0,80'di.
- 17.444 ağır hasarlı binanın 12.023'ünü yakaladı, 5.421'ini kaçırdı.
- En önemli zayıflık: hasarın %15'ten az olduğu bölgelerde ağır hasarlıların yalnızca %6'sını yakalıyor.

**9. Bölge kodları olmadan (Muhammet Emin)**
- Rastgele orman 0,866'dan 0,722'ye düşüyor; yalnızca bölge kodlarıyla 0,833.
- Yani model büyük ölçüde 2015 depreminin haritasını öğreniyor.

**10. K-Means (Emre)**
- Hedefi ve bölge kodlarını vermeden binaları 5 kümeye ayırdım. Ağır hasar oranları %14,2 ile %41,9 arasında.
- En düşük oran geniş alanlı, çimento harçlı tuğlanın sık olduğu kümede. Kümeler iç içe geçiyor (siluet 0,187), bu yüzden kaba profiller.

**11. Sınırlılıklar (Emre)**
- Tek deprem, sarsıntı şiddeti yok, modelin hiç görmediği bölge denenmedi.

**12. Sonuç (Muhammet Emin)**
- Ağır hasar büyük ölçüde öngörülebiliyor, ama başarının çoğu binanın yerinden geliyor.
- Model ön sıralama içindir, mühendisin yerini tutmaz.

## Kayıt kuralları

- Herkes bölümlerini ayrı dosyalar hâlinde kaydeder: `01_eminakif.mp4`, `03_emre.mp4` gibi. Başındaki sayı akıştaki sıradır.
- Yatay ekran, 1920×1080. Yazılar okunacak kadar yakınlaştırılır, bildirimler kapatılır.
- Ekranda ham veri satırı, `data/` içindeki dosyalar, şifre ya da kişisel mesaj görünmez.
- Yeni sayı söylenmez; sayılar final raporundan okunur.
- Süresini aşan bölüm yeniden kaydedilir.

## Yapılacaklar

- [x] Üç üye bu planı onaylar
- [ ] Teslim tarihine göre kayıt günü belirlenir
- [ ] Herkes bir kez süre tutarak prova yapar
- [ ] Kayıtlar Muhammet Emin ve Emin Akif'e gönderilir (depoya konmaz)
- [ ] Muhammet Emin ve Emin Akif birleştirir: `AdSoyad_OgrenciNo_RiskRadar_FET445_Presentation.mp4` (yükleyenin adıyla)
- [ ] Üç üye videoyu baştan sona izler
- [ ] YouTube'a herkese açık ya da liste dışı yüklenir, bağlantı raporun kapağına yazılır
