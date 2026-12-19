# RiskRadar

FET445 Veri Madenciliği dönem projesi: Nepal depremi bina hasar tahmini.

Bir binanın yapısal özelliklerine bakarak depremde ağır hasar alıp almayacağını tahmin ediyoruz. Veri: [Richter's Predictor, DrivenData](https://www.drivendata.org/competitions/57/nepal-earthquake/).

**Ekip:** Muhammet Emin Çapan, Emin Akif Erzurumlu, Emre Özkaya

## Kurulum

Python 3.11 gerekir. Depoyu OneDrive dışında bir klasöre klonlayın (ör. `C:\projeler`).

```powershell
git clone https://github.com/AkifErzurumlu/RiskRadar.git
cd RiskRadar
py -3.11 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m jupyter lab
```

Veri depoda yok: [data/README.md](data/README.md) adımlarını izleyin.

## Klasörler

| Yol | İçerik |
|---|---|
| `data/` | Ham veri (yalnızca kendi bilgisayarında) |
| `src/` | Ortak kod (`ortak.py`) |
| `notebooks/` | Üyelerin not defterleri |
| `docs/` | Plan ve belgeler |

## Çalıştırma sırası

Not defterleri eklendikçe burada listelenecek.

## Belgeler

- [Geliştirme planı](docs/PLAN.md)
- [Ekip kuralları](CONTRIBUTING.md)
