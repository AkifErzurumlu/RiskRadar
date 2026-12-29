# Veri Sözlüğü

Kaynak: DrivenData. (2019). *Richter's Predictor: Modeling Earthquake Damage.* 19 Aralık 2026'da https://www.drivendata.org/competitions/57/nepal-earthquake adresinden alındı.

260.601 bina, 38 özellik, 1 kimlik, 1 etiket. Boş hücre yok; "Eksik" sütunu her değişkendeki boş hücre yüzdesidir. Tek gizli eksik, `age` sütunundaki 995 kodudur.

Her satır bir binadır. Hedefi sızdırdığı için çıkarılan tek sütun `damage_grade`, kimlik olduğu için çıkarılan tek sütun `building_id`.

**Tahmin anı:** Deprem olmadan önce, elde yalnızca bina envanteri varken. "Biliniyor mu?" sütunu, bilginin o anda elde olup olmadığını söyler. Veri deprem sonrası anketle toplandığı için bu sütun sütun adlarına ve veri sayfasındaki açıklamalara dayanan bizim değerlendirmemizdir.

## Kimlik ve hedef

| Sütun | Anlamı | Kullanım | Tür | Eksik | Rol |
|---|---|---|---|---|---|
| `building_id` | Rastgele bina numarası | Yalnızca iki dosyayı birleştirmek için. Modele girmez | Kimlik numarası | %0 | Kimlik |
| `damage_grade` | Hasar seviyesi: 1 düşük, 2 orta, 3 neredeyse tam yıkım | Hedefi üretir. Modele özellik olarak girerse sızıntı olur | Sıralı | %0 | Dışarıda bırakılan (sızıntı) |
| `agir_hasar` | Bizim hedefimiz: `damage_grade` 3 ise 1, değilse 0 | Tahmin edilen değer | İkili (0/1) | %0 | Hedef |

## Konum

| Sütun | Anlamı | Değerler | Biliniyor mu? | Tür | Eksik | Rol |
|---|---|---|---|---|---|---|
| `geo_level_1_id` | En geniş bölge | 0–30 | Evet | Kategorik | %0 | Öznitelik |
| `geo_level_2_id` | Orta bölge | 0–1427 | Evet | Kategorik | %0 | Öznitelik |
| `geo_level_3_id` | En dar bölge | 0–12567 | Evet | Kategorik | %0 | Öznitelik |

Numaralar isimdir, büyüklük bildirmez. Bölge kodu bu depremin merkezine yakınlığı da dolaylı taşır. Başka bir depremde aynı ilişki geçerli olmaz; bu yüzden coğrafi kodsuz model de denenir.

## Sayısal

| Sütun | Anlamı | Aralık | Biliniyor mu? | Tür | Eksik | Rol |
|---|---|---|---|---|---|---|
| `count_floors_pre_eq` | Deprem öncesi kat sayısı | 1–9 | Evet, adı da "deprem öncesi" diyor | Sayısal | %0 | Öznitelik |
| `age` | Bina yaşı (yıl) | 0–200 ve 995 | Evet. **995 gerçek yaş değil**, 1.390 satırda var | Sayısal | %0 boş; %0,53 bilinmeyen (995) | Öznitelik |
| `area_percentage` | Taban alanı, normalize | 1–100 | Evet | Sayısal | %0 | Öznitelik |
| `height_percentage` | Yükseklik, normalize | 2–32 | Evet | Sayısal | %0 | Öznitelik |
| `count_families` | Binada yaşayan aile sayısı | 0–9 | Büyük olasılıkla. Deprem sonrası sayıldıysa taşınmalardan etkilenmiş olabilir | Sayısal | %0 | Öznitelik |

## Kategorik

Değerler harflerle gizlenmiş. Aynı harf farklı sütunlarda farklı anlama gelir.

| Sütun | Anlamı | Değerler | Biliniyor mu? | Tür | Eksik | Rol |
|---|---|---|---|---|---|---|
| `land_surface_condition` | Arazinin yüzey durumu | n, o, t | Evet | Kategorik | %0 | Öznitelik |
| `foundation_type` | Temel türü | h, i, r, u, w | Evet | Kategorik | %0 | Öznitelik |
| `roof_type` | Çatı türü | n, q, x | Evet | Kategorik | %0 | Öznitelik |
| `ground_floor_type` | Zemin kat türü | f, m, v, x, z | Evet | Kategorik | %0 | Öznitelik |
| `other_floor_type` | Üst katların türü | j, q, s, x | Evet | Kategorik | %0 | Öznitelik |
| `position` | Binanın konumlanışı | j, o, s, t | Evet | Kategorik | %0 | Öznitelik |
| `plan_configuration` | Bina planının biçimi | a, c, d, f, m, n, o, q, s, u | Evet | Kategorik | %0 | Öznitelik |
| `legal_ownership_status` | Arazinin mülkiyet durumu | a, r, v, w | Evet | Kategorik | %0 | Öznitelik |

## Taşıyıcı malzeme (0/1)

Hepsi `has_superstructure_` ile başlar. Bir bina birden çok malzeme içerebilir. Hepsi tahmin anında bilinir.

| Son ek | Anlamı | Tür | Eksik | Rol |
|---|---|---|---|---|
| `adobe_mud` | Kerpiç / çamur | İkili (0/1) | %0 | Öznitelik |
| `mud_mortar_stone` | Çamur harçlı taş | İkili (0/1) | %0 | Öznitelik |
| `stone_flag` | Taş levha | İkili (0/1) | %0 | Öznitelik |
| `cement_mortar_stone` | Çimento harçlı taş | İkili (0/1) | %0 | Öznitelik |
| `mud_mortar_brick` | Çamur harçlı tuğla | İkili (0/1) | %0 | Öznitelik |
| `cement_mortar_brick` | Çimento harçlı tuğla | İkili (0/1) | %0 | Öznitelik |
| `timber` | Ahşap | İkili (0/1) | %0 | Öznitelik |
| `bamboo` | Bambu | İkili (0/1) | %0 | Öznitelik |
| `rc_non_engineered` | Mühendislik hizmeti almamış betonarme | İkili (0/1) | %0 | Öznitelik |
| `rc_engineered` | Mühendislik hizmeti almış betonarme | İkili (0/1) | %0 | Öznitelik |
| `other` | Diğer | İkili (0/1) | %0 | Öznitelik |

## Konut dışı kullanım (0/1)

Hepsi `has_secondary_use` ile başlar. Deprem öncesi kullanımı anlattığı varsayılır, veri sayfası bunu açıkça yazmaz.

| Sütun | Anlamı | Tür | Eksik | Rol |
|---|---|---|---|---|
| `has_secondary_use` | Herhangi bir ikinci kullanım var mı | İkili (0/1) | %0 | Öznitelik |
| `has_secondary_use_agriculture` | Tarım | İkili (0/1) | %0 | Öznitelik |
| `has_secondary_use_hotel` | Otel | İkili (0/1) | %0 | Öznitelik |
| `has_secondary_use_rental` | Kiralık | İkili (0/1) | %0 | Öznitelik |
| `has_secondary_use_institution` | Kurum | İkili (0/1) | %0 | Öznitelik |
| `has_secondary_use_school` | Okul | İkili (0/1) | %0 | Öznitelik |
| `has_secondary_use_industry` | Sanayi | İkili (0/1) | %0 | Öznitelik |
| `has_secondary_use_health_post` | Sağlık ocağı | İkili (0/1) | %0 | Öznitelik |
| `has_secondary_use_gov_office` | Devlet dairesi | İkili (0/1) | %0 | Öznitelik |
| `has_secondary_use_use_police` | Polis (sütun adındaki çift `use` veri kaynağından geliyor) | İkili (0/1) | %0 | Öznitelik |
| `has_secondary_use_other` | Diğer | İkili (0/1) | %0 | Öznitelik |

## Sızıntı sonucu

Hasarı deprem sonrasında ölçen tek sütun `damage_grade`. Özellikler arasında hasar, onarım ya da yardım bilgisi yok. Dikkat edilecek tek sütun `count_families`; hedefle ilişkisi zayıf olduğu için (Cramér V 0,04) tutuluyor ve sınırlılıklarda yazılacak.
