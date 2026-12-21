"""Ekip karşılaştırması, karar eşikleri ve test kümesinin bir kez açılması (Issue #13).

Çalıştırma (depo kökünden):
    .venv\\Scripts\\python src/son_test.py hazirla     # yalnızca eğitim verisi: ÇD, eşli test, eşik
    .venv\\Scripts\\python src/son_test.py dene        # test adımının provası, eğitim verisinden ayrılan parçayla
    .venv\\Scripts\\python src/son_test.py ac --onay   # TEST KÜMESİNİ AÇAR, yalnızca bir kez

`hazirla` kazananı ve eşikleri docs/son_modeller.json dosyasına yazar; bu dosya test açılmadan
önce dondurulur. `ac` bu dosya yoksa ya da docs/test_sonucu.json zaten varsa çalışmaz.

Kazanan kuralı: ortalama ÇD ROC-AUC'si en yüksek model. Ona göre farkı anlamlı olmayan
(düzeltilmiş eşli t-testi, p > 0,05) modeller berabere sayılır ve BASITTEN_KARMASIGA
sırasında en önde olan seçilir.
"""
import argparse
import json
import sys
import time
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK))

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (average_precision_score, confusion_matrix, f1_score,
                             recall_score, roc_auc_score)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from xgboost import XGBClassifier

from src import ortak

DONDURULAN = KOK / "docs" / "son_modeller.json"
SONUC = KOK / "docs" / "test_sonucu.json"
BASITTEN_KARMASIGA = ["Lojistik regresyon", "Rastgele orman", "XGBoost", "HistGradientBoosting"]


def modeller():
    """Her üyenin en iyi modeli (69 öznitelik), ortak temel model ve kukla.

    Ayarlar üç defterdeki aramadan alınmıştır. Değer: (Pipeline, aynı anda kaç kat).
    """
    tohum = ortak.TOHUM

    def boru(aile, model):
        return Pipeline([("on_isleme", ortak.on_isleme(aile)), ("model", model)])

    return {
        "Kukla": (boru("agac", DummyClassifier(strategy="prior")), 4),
        "Lojistik regresyon": (boru("dogrusal", LogisticRegression(
            C=0.1, max_iter=1000, class_weight="balanced", random_state=tohum)), 4),
        # Emin Akif
        "Rastgele orman": (boru("agac", RandomForestClassifier(
            n_estimators=200, max_features="sqrt", min_samples_leaf=5,
            class_weight="balanced", n_jobs=-1, random_state=tohum)), 1),
        # Muhammet Emin
        "HistGradientBoosting": (boru("agac", HistGradientBoostingClassifier(
            learning_rate=0.05, max_leaf_nodes=63, min_samples_leaf=20,
            class_weight="balanced", random_state=tohum)), 1),
        # Emre
        "XGBoost": (boru("agac", XGBClassifier(
            learning_rate=0.1, max_depth=4, n_estimators=300, scale_pos_weight=2.0,
            tree_method="hist", n_jobs=1, random_state=tohum)), 4),
    }


def olc(y, olasilik, esik):
    tahmin = (olasilik >= esik).astype(int)
    return {
        "ROC-AUC": roc_auc_score(y, olasilik),
        "PR-AUC": average_precision_score(y, olasilik),
        "F1 makro": f1_score(y, tahmin, average="macro"),
        "Recall": recall_score(y, tahmin),
    }


def bootstrap(y, olasilik, esik, tekrar=1000):
    """Binaları yerine koyarak yeniden örnekler; %95 aralık (yüzdelik yöntemi)."""
    rng = np.random.default_rng(ortak.TOHUM)
    skorlar = []
    for _ in range(tekrar):
        satir = rng.integers(0, len(y), len(y))
        skorlar.append(olc(y[satir], olasilik[satir], esik))
    return pd.DataFrame(skorlar).quantile([0.025, 0.975])


def egitim_verisi():
    X, y = ortak.veri_yukle()
    X_egitim, X_test, y_egitim, y_test = ortak.bol(X, y)
    del X_test, y_test  # bu yolda test kümesi kullanılmaz
    return X_egitim, y_egitim


def kazanani_sec(katlar):
    ortalama = {ad: k["ROC-AUC"].mean() for ad, k in katlar.items() if ad != "Kukla"}
    lider = max(ortalama, key=ortalama.get)
    testler = {ad: ortak.esli_test(katlar[ad], katlar[lider]) for ad in ortalama if ad != lider}
    berabere = [lider] + [ad for ad, t in testler.items() if t["p"] > 0.05]
    return min(berabere, key=BASITTEN_KARMASIGA.index), lider, testler


def hazirla():
    if SONUC.exists():
        sys.exit("Test kümesi zaten açılmış; model ve eşik artık değiştirilemez.")
    X, y = egitim_verisi()
    katlar, cikti = {}, {}
    for ad, (model, paralel) in modeller().items():
        baslangic = time.perf_counter()
        sonuc = ortak.degerlendir(model, X, y, n_jobs=paralel)
        katlar[ad] = sonuc["katlar"]
        cikti[ad] = {"cd": sonuc["ozet"].drop("Süre (sn)").to_dict(),
                     "kat_roc_auc": sonuc["katlar"]["ROC-AUC"].round(6).tolist()}
        cikti[ad]["esik"] = 0.5 if ad == "Kukla" else ortak.esik_sec(model, X, y, n_jobs=paralel)
        print(ad, cikti[ad]["cd"], cikti[ad]["esik"], f"{time.perf_counter() - baslangic:.0f} sn", flush=True)

    kazanan, lider, testler = kazanani_sec(katlar)
    print("\nLider:", lider, "| Kazanan:", kazanan)
    print(pd.DataFrame(testler).T.to_string())
    DONDURULAN.write_text(json.dumps({
        "kazanan": kazanan, "lider": lider, "esli_test_lidere_gore": testler, "modeller": cikti,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Yazıldı:", DONDURULAN.relative_to(KOK))


def son_adim(X_egitim, y_egitim, X_yeni, y_yeni, dondurulan):
    """Modelleri eğitim verisinin tamamında kurar, yeni veride bir kez ölçer."""
    y_yeni = np.asarray(y_yeni)

    def tek(ad, model):
        esik = dondurulan["modeller"][ad]["esik"]
        esik = esik["esik"] if isinstance(esik, dict) else esik
        olasilik = model.fit(X_egitim, y_egitim).predict_proba(X_yeni)[:, 1]
        return ad, esik, olasilik

    tahminler = [tek(ad, model) for ad, (model, _) in modeller().items()]
    araliklar = Parallel(n_jobs=4)(delayed(bootstrap)(y_yeni, o, e) for _, e, o in tahminler)
    sonuc = {}
    for (ad, esik, olasilik), aralik in zip(tahminler, araliklar):
        tahmin = (olasilik >= esik).astype(int)
        sonuc[ad] = {
            "esik": esik,
            "skor": {k: round(float(v), 4) for k, v in olc(y_yeni, olasilik, esik).items()},
            "aralik_95": {k: [round(float(v), 4) for v in aralik[k]] for k in aralik},
            "esik_0_5": {k: round(float(v), 4) for k, v in olc(y_yeni, olasilik, 0.5).items()},
            "karisiklik_matrisi": confusion_matrix(y_yeni, tahmin).tolist(),
        }
    return {"kazanan": dondurulan["kazanan"], "bina_sayisi": len(y_yeni), "modeller": sonuc}


def yazdir(sonuc):
    satirlar = []
    for ad, s in sonuc["modeller"].items():
        satir = {"Model": ad + (" (kazanan)" if ad == sonuc["kazanan"] else ""), "Eşik": s["esik"]}
        for olcut, deger in s["skor"].items():
            alt, ust = s["aralik_95"][olcut]
            satir[olcut] = f"{deger:.3f} [{alt:.3f}; {ust:.3f}]"
        satirlar.append(satir)
    print(pd.DataFrame(satirlar).set_index("Model").to_string())
    print("Karışıklık matrisi (satır: gerçek 0/1, sütun: tahmin 0/1):",
          sonuc["modeller"][sonuc["kazanan"]]["karisiklik_matrisi"])


def dondurulani_oku():
    if not DONDURULAN.exists():
        sys.exit("Önce `hazirla` çalıştırılmalı.")
    return json.loads(DONDURULAN.read_text(encoding="utf-8"))


def dene():
    dondurulan = dondurulani_oku()
    X, y = ortak.ayar_ornegi(*egitim_verisi())
    X_a, X_b, y_a, y_b = train_test_split(X, y, test_size=0.2, stratify=y, random_state=ortak.TOHUM)
    print("PROVA: test kümesi değil, ayar örneğinden ayrılan", len(y_b), "bina")
    yazdir(son_adim(X_a, y_a, X_b, y_b, dondurulan))


def ac(onay):
    if SONUC.exists():
        sys.exit("Test kümesi zaten açılmış: docs/test_sonucu.json. İkinci kez açılmaz.")
    dondurulan = dondurulani_oku()
    if not onay:
        sys.exit("Test kümesi yalnızca bir kez açılır. Ekip onayladıysa --onay ekleyin.")
    X, y = ortak.veri_yukle()
    X_egitim, X_test, y_egitim, y_test = ortak.bol(X, y)
    sonuc = son_adim(X_egitim, y_egitim, X_test, y_test, dondurulan)
    SONUC.write_text(json.dumps(sonuc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    yazdir(sonuc)


if __name__ == "__main__":
    ayristirici = argparse.ArgumentParser(description="Ekip karşılaştırması ve test kümesi")
    ayristirici.add_argument("adim", choices=["hazirla", "dene", "ac"])
    ayristirici.add_argument("--onay", action="store_true", help="test kümesini açmak için gerekli")
    secenek = ayristirici.parse_args()
    {"hazirla": hazirla, "dene": dene, "ac": lambda: ac(secenek.onay)}[secenek.adim]()
