# Veri Sözlüğü

Kaynak: DrivenData. (2019). *Richter's Predictor: Modeling Earthquake Damage.* 19 Aralık 2026'da https://www.drivendata.org/competitions/57/nepal-earthquake adresinden alındı.

260.601 bina, 38 özellik, 1 kimlik, 1 etiket. Eksik değer yok.

**Tahmin anı:** Deprem olmadan önce, elde yalnızca bina envanteri varken. "Biliniyor mu?" sütunu, bilginin o anda elde olup olmadığını söyler. Veri deprem sonrası anketle toplandığı için bu sütun sütun adlarına ve veri sayfasındaki açıklamalara dayanan bizim değerlendirmemizdir.

## Kimlik ve hedef

| Sütun | Anlamı | Kullanım |
|---|---|---|
| `building_id` | Rastgele bina numarası | Yalnızca iki dosyayı birleştirmek için. Modele girmez |
| `damage_grade` | Hasar seviyesi: 1 düşük, 2 orta, 3 neredeyse tam yıkım | Hedefi üretir. Modele özellik olarak girerse sızıntı olur |
| `agir_hasar` | Bizim hedefimiz: `damage_grade` 3 ise 1, değilse 0 | Tahmin edilen değer |

## Konum

| Sütun | Anlamı | Değerler | Biliniyor mu? |
|---|---|---|---|
| `geo_level_1_id` | En geniş bölge | 0–30 | Evet |
| `geo_level_2_id` | Orta bölge | 0–1427 | Evet |
| `geo_level_3_id` | En dar bölge | 0–12567 | Evet |

Numaralar isimdir, büyüklük bildirmez. Bölge kodu bu depremin merkezine yakınlığı da dolaylı taşır. Başka bir depremde aynı ilişki geçerli olmaz; bu yüzden coğrafi kodsuz model de denenir.

## Sayısal

| Sütun | Anlamı | Aralık | Biliniyor mu? |
|---|---|---|---|
| `count_floors_pre_eq` | Deprem öncesi kat sayısı | 1–9 | Evet, adı da "deprem öncesi" diyor |
| `age` | Bina yaşı (yıl) | 0–200 ve 995 | Evet. **995 gerçek yaş değil**, 1.390 satırda var |
| `area_percentage` | Taban alanı, normalize | 1–100 | Evet |
| `height_percentage` | Yükseklik, normalize | 2–32 | Evet |
| `count_families` | Binada yaşayan aile sayısı | 0–9 | Büyük olasılıkla. Deprem sonrası sayıldıysa taşınmalardan etkilenmiş olabilir |

## Kategorik

Değerler harflerle gizlenmiş. Aynı harf farklı sütunlarda farklı anlama gelir.

| Sütun | Anlamı | Değerler | Biliniyor mu? |
|---|---|---|---|
| `land_surface_condition` | Arazinin yüzey durumu | n, o, t | Evet |
| `foundation_type` | Temel türü | h, i, r, u, w | Evet |
| `roof_type` | Çatı türü | n, q, x | Evet |
| `ground_floor_type` | Zemin kat türü | f, m, v, x, z | Evet |
| `other_floor_type` | Üst katların türü | j, q, s, x | Evet |
| `position` | Binanın konumlanışı | j, o, s, t | Evet |
| `plan_configuration` | Bina planının biçimi | a, c, d, f, m, n, o, q, s, u | Evet |
| `legal_ownership_status` | Arazinin mülkiyet durumu | a, r, v, w | Evet |

## Taşıyıcı malzeme (0/1)

Hepsi `has_superstructure_` ile başlar. Bir bina birden çok malzeme içerebilir. Hepsi tahmin anında bilinir.

| Son ek | Anlamı |
|---|---|
| `adobe_mud` | Kerpiç / çamur |
| `mud_mortar_stone` | Çamur harçlı taş |
| `stone_flag` | Taş levha |
| `cement_mortar_stone` | Çimento harçlı taş |
| `mud_mortar_brick` | Çamur harçlı tuğla |
| `cement_mortar_brick` | Çimento harçlı tuğla |
| `timber` | Ahşap |
| `bamboo` | Bambu |
| `rc_non_engineered` | Mühendislik hizmeti almamış betonarme |
| `rc_engineered` | Mühendislik hizmeti almış betonarme |
| `other` | Diğer |

## Konut dışı kullanım (0/1)

Hepsi `has_secondary_use` ile başlar. Deprem öncesi kullanımı anlattığı varsayılır, veri sayfası bunu açıkça yazmaz.

| Sütun | Anlamı |
|---|---|
| `has_secondary_use` | Herhangi bir ikinci kullanım var mı |
| `has_secondary_use_agriculture` | Tarım |
| `has_secondary_use_hotel` | Otel |
| `has_secondary_use_rental` | Kiralık |
| `has_secondary_use_institution` | Kurum |
| `has_secondary_use_school` | Okul |
| `has_secondary_use_industry` | Sanayi |
| `has_secondary_use_health_post` | Sağlık ocağı |
| `has_secondary_use_gov_office` | Devlet dairesi |
| `has_secondary_use_use_police` | Polis (sütun adındaki çift `use` veri kaynağından geliyor) |
| `has_secondary_use_other` | Diğer |

## Sızıntı sonucu

Hasarı deprem sonrasında ölçen tek sütun `damage_grade`. Özellikler arasında hasar, onarım ya da yardım bilgisi yok. Dikkat edilecek tek sütun `count_families`; hedefle ilişkisi zayıf olduğu için (Cramér V 0,04) tutuluyor ve sınırlılıklarda yazılacak.
