"""RiskRadar ortak kodu.

Herkesin defteri veri yükleme, bölme, ön işleme, katlar ve ölçütleri buradan alır.
Sözleşme: docs/PLAN.md -> "src/ortak.py sözleşmesi". İmzaları değiştirmeden önce
üç üye anlaşır.

Defterden kullanım:
    import sys
    sys.path.append("..")
    from src import ortak

    X, y = ortak.veri_yukle()
    X_egitim, X_test, y_egitim, y_test = ortak.bol(X, y)
    del X_test, y_test  # test kümesi "Test kümesini açma" adımına kadar kilitli
"""

import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.compose import ColumnTransformer
from sklearn.feature_selection import chi2
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.model_selection import (
    RepeatedStratifiedKFold,
    StratifiedKFold,
    cross_val_predict,
    cross_validate,
    train_test_split,
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler, TargetEncoder

TOHUM = 42
VERI_KLASORU = Path(__file__).resolve().parent.parent / "data" / "raw"

# Sütun grupları (docs/VERI-SOZLUGU.md)
SAYISAL = [
    "count_floors_pre_eq",
    "age",
    "area_percentage",
    "height_percentage",
    "count_families",
]
KATEGORIK = [
    "land_surface_condition",
    "foundation_type",
    "roof_type",
    "ground_floor_type",
    "other_floor_type",
    "position",
    "plan_configuration",
    "legal_ownership_status",
]
COGRAFI = ["geo_level_1_id", "geo_level_2_id", "geo_level_3_id"]
# EDA kararı: 31 değerli 1. seviye one-hot, çok değerli 2. ve 3. seviye hedef kodlama
COGRAFI_ONE_HOT = ["geo_level_1_id"]
COGRAFI_HEDEF = ["geo_level_2_id", "geo_level_3_id"]
BILINMEYEN_YAS = 995  # gerçek yaş değil, bir kod

# cross_validate ölçüt adları -> tablolardaki adlar
OLCUTLER = {
    "roc_auc": "ROC-AUC",
    "average_precision": "PR-AUC",
    "f1_macro": "F1 makro",
    "recall": "Recall",
}


# ---------------------------------------------------------------------------
# Veri
# ---------------------------------------------------------------------------

def veri_yukle(klasor=VERI_KLASORU):
    """İki CSV'yi building_id ile birleştirir, X ve y döndürür.

    - y: agir_hasar (damage_grade 3 ise 1, değilse 0).
    - building_id ve damage_grade X'e girmez; damage_grade girerse sızıntı olur.
    - age = 995 gerçek yaş değildir: age boş (NaN) yapılır, ayrıca
      yas_bilinmiyor = 1 sütunu eklenir. Boş değer Pipeline içinde doldurulur.
      Bu adım satır satır yapılır, veriden bir şey öğrenmez; bu yüzden
      Pipeline dışında olması sızıntı değildir.
    """
    klasor = Path(klasor)
    degerler = pd.read_csv(klasor / "train_values.csv")
    etiketler = pd.read_csv(klasor / "train_labels.csv")
    veri = degerler.merge(etiketler, on="building_id", validate="one_to_one")

    y = (veri["damage_grade"] == 3).astype(int).rename("agir_hasar")
    X = veri.drop(columns=["building_id", "damage_grade"])

    X["yas_bilinmiyor"] = (X["age"] == BILINMEYEN_YAS).astype(int)
    X["age"] = X["age"].where(X["age"] != BILINMEYEN_YAS, np.nan)
    return X, y


def ikili_sutunlar(X):
    """0/1 sütunlar: has_superstructure_*, has_secondary_use* ve yas_bilinmiyor."""
    return [s for s in X.columns if s.startswith("has_") or s == "yas_bilinmiyor"]


def bol(X, y):
    """Hedefe göre katmanlı %80 eğitim / %20 test.

    Döndürür: X_egitim, X_test, y_egitim, y_test
    Test kümesi yalnızca "Test kümesini açma" adımında, ekip birlikteyken kullanılır.
    """
    return train_test_split(X, y, test_size=0.2, stratify=y, random_state=TOHUM)


def ayar_ornegi(X, y, satir=60_000):
    """Ayar araması için eğitim verisinden katmanlı 60 bin satır.

    Yalnızca X_egitim, y_egitim ile çağır. Döndürür: X_ayar, y_ayar
    """
    X_ayar, _, y_ayar, _ = train_test_split(
        X, y, train_size=satir, stratify=y, random_state=TOHUM
    )
    return X_ayar, y_ayar


# ---------------------------------------------------------------------------
# Ön işleme
# ---------------------------------------------------------------------------

class YuksekKorelasyonAt(BaseEstimator, TransformerMixin):
    """|r| eşiği aşan her sayısal çiftten ikincisini atar.

    Hangi sütunun atılacağı fit sırasında, yalnızca eğitim katından öğrenilir.
    Bu yüzden Pipeline içinde durur.
    """

    def __init__(self, esik=0.95):
        self.esik = esik

    def fit(self, X, y=None):
        X = pd.DataFrame(X)
        self.feature_names_in_ = np.asarray(X.columns, dtype=object)
        korelasyon = X.corr().abs()
        ust = korelasyon.where(np.triu(np.ones(korelasyon.shape, dtype=bool), k=1))
        self.atilanlar_ = [s for s in ust.columns if (ust[s] > self.esik).any()]
        self.kalanlar_ = [s for s in X.columns if s not in self.atilanlar_]
        return self

    def transform(self, X):
        return pd.DataFrame(X)[self.kalanlar_]

    def get_feature_names_out(self, input_features=None):
        return np.asarray(self.kalanlar_, dtype=object)


def on_isleme(aile, X=None):
    """Öğrenilmemiş ColumnTransformer döndürür.

    aile = "dogrusal": 5 sayısal sütun ölçeklenir; kategorikler ve geo_level_1_id one-hot;
                       geo_level_2_id ve geo_level_3_id hedef kodlama.
    aile = "agac":     aynısı, ölçekleme yok.
    İkisinde de önce yüksek korelasyonlu (|r| > 0,95) sayısal sütunlardan biri atılır
    ve boş age değeri medyanla doldurulur.
    0/1 sütunlar ve one-hot sütunlar ölçeklenmez, 0/1 kalır. Böylece χ² gibi
    negatif değer kabul etmeyen yöntemler bunlarda çalışır (bkz. ki_kare_ikili).

    X verilirse sütun listeleri oradan alınır (ör. coğrafi kodsuz deneme için).
    Verilmezse veri_yukle() çıktısındaki tüm sütunlar beklenir.

    Uyarı: TargetEncoder hiçbir zaman Pipeline dışında fit edilmez.
    """
    if aile not in ("dogrusal", "agac"):
        raise ValueError('aile "dogrusal" ya da "agac" olmalı')

    if X is None:
        sayisal, ikili = SAYISAL, _varsayilan_ikili()
        one_hot = KATEGORIK + COGRAFI_ONE_HOT
        hedef = COGRAFI_HEDEF
    else:
        sayisal = [s for s in SAYISAL if s in X.columns]
        ikili = ikili_sutunlar(X)
        one_hot = [s for s in KATEGORIK + COGRAFI_ONE_HOT if s in X.columns]
        hedef = [s for s in COGRAFI_HEDEF if s in X.columns]

    sayisal_adimlar = [
        ("korelasyon", YuksekKorelasyonAt(esik=0.95)),
        ("doldur", SimpleImputer(strategy="median")),
    ]
    if aile == "dogrusal":
        sayisal_adimlar.append(("olcekle", StandardScaler()))

    parcalar = [
        ("sayisal", Pipeline(sayisal_adimlar), sayisal),
        ("ikili", "passthrough", ikili),
        ("kategorik", OneHotEncoder(handle_unknown="ignore", sparse_output=False), one_hot),
    ]
    if hedef:
        hedef_kodlama = TargetEncoder(
            target_type="binary",
            cv=StratifiedKFold(5, shuffle=True, random_state=TOHUM),
        )
        parcalar.append(("cografi", hedef_kodlama, hedef))

    return ColumnTransformer(parcalar, remainder="drop", verbose_feature_names_out=False)


def _varsayilan_ikili():
    malzemeler = [
        "adobe_mud", "mud_mortar_stone", "stone_flag", "cement_mortar_stone",
        "mud_mortar_brick", "cement_mortar_brick", "timber", "bamboo",
        "rc_non_engineered", "rc_engineered", "other",
    ]
    kullanimlar = [
        "agriculture", "hotel", "rental", "institution", "school", "industry",
        "health_post", "gov_office", "use_police", "other",
    ]
    return (
        [f"has_superstructure_{m}" for m in malzemeler]
        + ["has_secondary_use"]
        + [f"has_secondary_use_{k}" for k in kullanimlar]
        + ["yas_bilinmiyor"]
    )


def ki_kare_ikili(X, y):
    """χ² skoru, yalnızca 0/1 sütunlarda (one-hot ve ikili). SelectKBest ile kullanılır.

    χ² negatif değer kabul etmez. Ölçeklenmiş sayısal ve hedef kodlanmış sütunlar
    0/1 olmadığı için skor almaz (NaN); SelectKBest onları hiç seçmez.
    Kullanım: SelectKBest(ortak.ki_kare_ikili, k=20)
    """
    X = np.asarray(X, dtype=float)
    ikili_mi = np.all((X == 0) | (X == 1), axis=0)
    skor = np.full(X.shape[1], np.nan)
    p = np.full(X.shape[1], np.nan)
    if ikili_mi.any():
        skor[ikili_mi], p[ikili_mi] = chi2(X[:, ikili_mi], y)
    return skor, p


# ---------------------------------------------------------------------------
# Değerlendirme
# ---------------------------------------------------------------------------

def katlar():
    """Ortak 5 kat x 3 tekrar. Herkes aynı katları kullanır; eşli test buna dayanır."""
    return RepeatedStratifiedKFold(n_splits=5, n_repeats=3, random_state=TOHUM)


def degerlendir(model, X, y, cv=None, n_jobs=1):
    """Modeli ortak katlarda ölçer.

    Döndürür: sözlük
      "ozet":  4 ölçütün ÇD ortalama ± ss'si, eğitim ROC-AUC ve süre (pd.Series)
      "katlar": her katın skorları (pd.DataFrame, esli_test için)
    Model zaten n_jobs=-1 kullanıyorsa burada n_jobs=1 bırak.
    """
    cv = katlar() if cv is None else cv
    baslangic = time.perf_counter()
    sonuc = cross_validate(
        model, X, y, cv=cv, scoring=list(OLCUTLER),
        return_train_score=True, n_jobs=n_jobs,
    )
    sure = time.perf_counter() - baslangic

    kat_skorlari = pd.DataFrame({ad: sonuc[f"test_{olcut}"] for olcut, ad in OLCUTLER.items()})
    ozet = {}
    for ad in OLCUTLER.values():
        ozet[f"{ad} (ÇD)"] = f"{kat_skorlari[ad].mean():.3f} ± {kat_skorlari[ad].std():.3f}"
    ozet["Eğitim ROC-AUC"] = f"{sonuc['train_roc_auc'].mean():.3f}"
    ozet["Süre (sn)"] = round(sure, 1)
    return {"ozet": pd.Series(ozet), "katlar": kat_skorlari}


def secim_karsilastir(teknikler, X, y, cv=None, n_jobs=1):
    """10 teknik tablosu için ortak ölçüm.

    teknikler: {"ad": öğrenilmemiş seçici} sözlüğü. Seçici sklearn uyumlu olmalı
               (get_support() vermeli), ör. SelectKBest, SelectFromModel, RFE.
    Her teknik aynı Pipeline'a girer: on_isleme("dogrusal") -> seçici -> lojistik regresyon.
    "Tüm öznitelikler" referans olarak kendiliğinden eklenir.
    X, y olarak 60 bin satırlık ayar örneğini ver.

    Döndürür: sözlük
      "tablo":   teknik başına ölçütler ve ortalama seçilen öznitelik sayısı
      "siklik":  her özniteliğin her teknikte katların ne kadarında seçildiği (0–1)
      "katlar":  {teknik: kat skorları} (esli_test için)
    """
    cv = katlar() if cv is None else cv
    tum = {"Tüm öznitelikler": "passthrough", **teknikler}
    satirlar, sikliklar, kat_tablolari = [], {}, {}

    for ad, secici in tum.items():
        model = Pipeline([
            ("on_isleme", on_isleme("dogrusal", X)),
            ("secim", secici),
            ("model", LogisticRegression(max_iter=1000, class_weight="balanced", random_state=TOHUM)),
        ])
        baslangic = time.perf_counter()
        sonuc = cross_validate(
            model, X, y, cv=cv, scoring=list(OLCUTLER),
            return_estimator=True, n_jobs=n_jobs,
        )
        sure = time.perf_counter() - baslangic

        secimler = []
        for egitilmis in sonuc["estimator"]:
            adlar = egitilmis.named_steps["on_isleme"].get_feature_names_out()
            if ad == "Tüm öznitelikler":
                maske = np.ones(len(adlar), dtype=bool)
            else:
                maske = egitilmis.named_steps["secim"].get_support()
            secimler.append(pd.Series(maske, index=adlar))
        secim_tablosu = pd.concat(secimler, axis=1).fillna(False)
        sikliklar[ad] = secim_tablosu.mean(axis=1)

        kat_skorlari = pd.DataFrame({a: sonuc[f"test_{o}"] for o, a in OLCUTLER.items()})
        kat_tablolari[ad] = kat_skorlari
        satir = {"Teknik": ad, "Öznitelik sayısı (ort)": round(secim_tablosu.sum().mean(), 1)}
        for a in OLCUTLER.values():
            satir[f"{a} (ÇD)"] = f"{kat_skorlari[a].mean():.3f} ± {kat_skorlari[a].std():.3f}"
        satir["Süre (sn)"] = round(sure, 1)
        satirlar.append(satir)

    return {
        "tablo": pd.DataFrame(satirlar).set_index("Teknik"),
        "siklik": pd.DataFrame(sikliklar).fillna(0.0),
        "katlar": kat_tablolari,
    }


def esik_sec(model, X, y, n_jobs=1):
    """Kat dışı (out-of-fold) tahminlerden karar eşiği seçer. Test kümesi kullanılmaz.

    Kat dışı olasılıklar 5 katlı katmanlı ÇD ile alınır (tekrarlı katlar her satırı
    birden çok kez tahmin ettiği için burada kullanılamaz). 0,05–0,95 arası eşikler
    denenir, F1 makroyu en yüksek yapan seçilir.

    Döndürür: sözlük {"esik", "f1_makro", "f1_makro_0_5"}
    """
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=TOHUM)
    olasilik = cross_val_predict(model, X, y, cv=cv, method="predict_proba", n_jobs=n_jobs)[:, 1]
    esikler = np.round(np.arange(0.05, 0.951, 0.01), 2)
    skorlar = [f1_score(y, (olasilik >= e).astype(int), average="macro") for e in esikler]
    en_iyi = int(np.argmax(skorlar))
    return {
        "esik": float(esikler[en_iyi]),
        "f1_makro": float(skorlar[en_iyi]),
        "f1_makro_0_5": float(f1_score(y, (olasilik >= 0.5).astype(int), average="macro")),
    }


def esli_test(a, b, olcut="ROC-AUC", n_splits=5):
    """Aynı katlarda ölçülmüş iki model için düzeltilmiş eşli t-testi (Nadeau–Bengio).

    a, b: degerlendir() çıktısı (sözlük), kat skoru tablosu ya da skor dizisi.
    Düzeltme: k katlı ÇD'de test/eğitim oranı 1 / (k - 1).
    Döndürür: sözlük {"fark", "t", "p"}. p > 0,05 ise fark gerçek sayılmaz.
    """
    a, b = _kat_skoru(a, olcut), _kat_skoru(b, olcut)
    if len(a) != len(b):
        raise ValueError("İki model aynı katlarda ölçülmeli")
    fark = a - b
    j = len(fark)
    oran = 1 / (n_splits - 1)
    varyans = fark.var(ddof=1)
    if varyans == 0:
        return {"fark": float(fark.mean()), "t": np.nan, "p": 1.0 if fark.mean() == 0 else 0.0}
    t = fark.mean() / np.sqrt((1 / j + oran) * varyans)
    p = 2 * stats.t.sf(abs(t), df=j - 1)
    return {"fark": float(fark.mean()), "t": float(t), "p": float(p)}


def _kat_skoru(sonuc, olcut):
    if isinstance(sonuc, dict):
        sonuc = sonuc["katlar"]
    if isinstance(sonuc, pd.DataFrame):
        sonuc = sonuc[olcut]
    return np.asarray(sonuc, dtype=float)
