"""10 teknik tablosu ve ortak öznitelik seti (Issue #10).

Çalıştırma (depo kökünden, yaklaşık 6 dakika):
    .venv\\Scripts\\python src/ortak_set.py            # 15 katın tamamı
    .venv\\Scripts\\python src/ortak_set.py --kat 2    # hızlı deneme

Seçiciler üç üyenin defterindeki tanımlarla aynıdır. Yalnızca eğitim verisindeki 60 bin
satırlık ayar örneği kullanılır, test kümesi bölmeden hemen sonra silinir.

Geri eleme yaklaşık 3 saat sürdüğü için burada yeniden çalıştırılmaz. Kat sayıları Emre'nin
defterindeki (EmreOzkaya_..._1.ipynb, bölüm 6.1) ısı haritasından alınmıştır.

Ortak set kuralı: özniteliği değerlendirebilen tekniklerin yarısından fazlası seçtiyse girer.
χ² yalnızca 0/1 sütunları puanlar. Bu yüzden 0/1 sütunlarda 10 teknikten en az 6, diğer
sütunlarda 9 teknikten en az 5 oy gerekir. Oylama her katın eğitim bölümünde yeniden yapılır.
"""
import argparse
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_selection import (RFE, SelectFromModel, SelectKBest, SequentialFeatureSelector,
                                       f_classif, mutual_info_classif, r_regression)
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, f1_score, recall_score, roc_auc_score
from sklearn.model_selection import StratifiedKFold
from sklearn.tree import DecisionTreeClassifier

from src import ortak

# Geri elemenin her özniteliği 15 katın kaçında seçtiği
GERI_ELEME = {
    "geo_level_1_id": 15, "geo_level_2_id": 15, "geo_level_3_id": 15, "age": 15,
    "has_superstructure_cement_mortar_brick": 15, "foundation_type_i": 15,
    "has_superstructure_mud_mortar_stone": 11, "has_secondary_use": 11, "ground_floor_type_v": 9,
    "other_floor_type_j": 7, "area_percentage": 6, "ground_floor_type_f": 6, "ground_floor_type_x": 5,
    "other_floor_type_q": 2, "plan_configuration_q": 1, "plan_configuration_u": 1,
    "has_superstructure_cement_mortar_stone": 1,
}

T, K = ortak.TOHUM, 10
DENGELI = {"class_weight": "balanced", "random_state": T}


def lojistik(C=1.0):
    return LogisticRegression(C=C, max_iter=1000, **DENGELI)


def mi_skoru(X, y):
    X, y = np.asarray(X, dtype=float), np.asarray(y)
    satirlar = np.random.default_rng(T).choice(len(y), size=min(20_000, len(y)), replace=False)
    Xo, yo = X[satirlar], y[satirlar]
    kesikli = np.all((Xo == 0) | (Xo == 1), axis=0)
    return mutual_info_classif(Xo, yo, discrete_features=kesikli, random_state=T)


def korelasyon_skoru(X, y):
    return np.abs(np.nan_to_num(r_regression(np.asarray(X, dtype=float), y)))


def teknikler():
    agac = {"max_features": K, "threshold": -float("inf")}
    return {
        "Karşılıklı bilgi": SelectKBest(mi_skoru, k=K),
        "ANOVA F": SelectKBest(f_classif, k=K),
        "χ² (yalnızca 0/1)": SelectKBest(ortak.ki_kare_ikili, k=K),
        "Hedefle korelasyon": SelectKBest(korelasyon_skoru, k=K),
        "L1 lojistik": SelectFromModel(
            LogisticRegression(l1_ratio=1, solver="liblinear", C=0.005, **DENGELI), threshold=1e-5),
        "Rastgele orman önemi": SelectFromModel(
            RandomForestClassifier(n_estimators=200, min_samples_leaf=5, n_jobs=1, **DENGELI), **agac),
        "Karar ağacı önemi": SelectFromModel(DecisionTreeClassifier(min_samples_leaf=100, **DENGELI), **agac),
        "RFE": RFE(lojistik(0.1), n_features_to_select=K),
        "İleri seçim": SequentialFeatureSelector(
            lojistik(0.1), n_features_to_select=K, direction="forward", scoring="roc_auc",
            cv=StratifiedKFold(3, shuffle=True, random_state=T), n_jobs=1),
    }


def olc(Xe, ye, Xd, yd, maske):
    m = lojistik().fit(Xe[:, maske], ye)
    p, t = m.predict_proba(Xd[:, maske])[:, 1], m.predict(Xd[:, maske])
    return [roc_auc_score(yd, p), average_precision_score(yd, p),
            f1_score(yd, t, average="macro"), recall_score(yd, t)]


def ortak_maske(adlar, ikili, oylar, geri_en_cok):
    """Çoğunluk kuralı. Geri eleme 15/15 seçtiyse oy sayılır, 0/15 ise sayılmaz.

    Arada kalanların hangi katta seçildiği bilinmediği için iki uç denenir:
    geri_en_cok=False hiç seçilmemiş, True hep seçilmiş sayar.
    """
    geri = np.array([GERI_ELEME.get(a, 0) == 15 or (geri_en_cok and GERI_ELEME.get(a, 0) > 0) for a in adlar])
    return oylar + geri >= np.where(ikili, 6, 5)


def kat_calistir(egitim, dogrulama, X, y):
    on_isleme = ortak.on_isleme("dogrusal", X)
    ye, yd = y.iloc[egitim], y.iloc[dogrulama]
    Xe = np.asarray(on_isleme.fit_transform(X.iloc[egitim], ye), dtype=float)
    Xd = np.asarray(on_isleme.transform(X.iloc[dogrulama]), dtype=float)
    adlar = [str(a) for a in on_isleme.get_feature_names_out()]

    maskeler = {ad: secici.fit(Xe, ye).get_support() for ad, secici in teknikler().items()}
    oylar = np.sum(list(maskeler.values()), axis=0)
    ikili = np.all((Xe == 0) | (Xe == 1), axis=0)
    kumeler = {
        "Tüm öznitelikler": np.ones(len(adlar), dtype=bool), **maskeler,
        "Ortak set (alt uç)": ortak_maske(adlar, ikili, oylar, False),
        "Ortak set (üst uç)": ortak_maske(adlar, ikili, oylar, True),
    }
    return {ad: {"skor": olc(Xe, ye, Xd, yd, m), "secilen": [a for a, s in zip(adlar, m) if s]}
            for ad, m in kumeler.items()}


def main():
    ayristirici = argparse.ArgumentParser(description="10 teknik tablosu ve ortak set")
    ayristirici.add_argument("--kat", type=int, default=15, help="kaç kat çalışsın (en fazla 15)")
    ayristirici.add_argument("--paralel", type=int, default=6, help="aynı anda çalışan kat sayısı")
    secenek = ayristirici.parse_args()

    X, y = ortak.veri_yukle()
    X_egitim, X_test, y_egitim, y_test = ortak.bol(X, y)
    del X, y, X_test, y_test  # test kümesi kilitli
    X_ayar, y_ayar = ortak.ayar_ornegi(X_egitim, y_egitim)
    bolmeler = list(ortak.katlar().split(X_ayar, y_ayar))[:secenek.kat]
    katlar = Parallel(n_jobs=secenek.paralel)(delayed(kat_calistir)(e, d, X_ayar, y_ayar) for e, d in bolmeler)

    olcutler = list(ortak.OLCUTLER.values())
    skorlar = {ad: pd.DataFrame([k[ad]["skor"] for k in katlar], columns=olcutler) for ad in katlar[0]}
    satirlar = []
    for ad, s in skorlar.items():
        satir = {"Teknik": ad, "Öznitelik (ort)": round(np.mean([len(k[ad]["secilen"]) for k in katlar]), 1)}
        satir |= {o: f"{s[o].mean():.4f} ± {s[o].std():.4f}" for o in olcutler}
        if ad != "Tüm öznitelikler" and len(katlar) > 1:
            test = ortak.esli_test(s, skorlar["Tüm öznitelikler"])
            satir |= {"ROC-AUC farkı": round(test["fark"], 4), "p": f"{test['p']:.1g}"}
        satirlar.append(satir)
    print(pd.DataFrame(satirlar).set_index("Teknik").to_string())

    sayim = pd.DataFrame({ad: Counter(a for k in katlar for a in k[ad]["secilen"])
                          for ad in katlar[0] if ad != "Tüm öznitelikler"})
    sayim.insert(9, "Geri eleme (15 kat)", pd.Series(GERI_ELEME))
    sayim = sayim.fillna(0).astype(int)
    print(f"\nÖznitelikler {len(katlar)} katın kaçında seçildi?")
    print(sayim.loc[sayim.sum(axis=1).sort_values(ascending=False).index].to_string())


if __name__ == "__main__":
    main()
