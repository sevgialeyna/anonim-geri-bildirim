"""
E1 - Davranış kategorisi sınıflandırma: referans (baseline) modeller
Veri: data/sentetik/yorumlar.csv (300 kurgusal yorum, 6 kategori, 50'şer)

Küçük veri nedeniyle 5 katlı tabakalı çapraz doğrulama, 5 farklı tohumla
tekrarlanır (toplam 25 katman). Her model için makro F1 ve doğruluk
ortalama ± standart sapma olarak; en iyi model için kategori bazında F1 ve
karışıklık matrisi raporlanır. Modeller arası fark McNemar testiyle sınanır.
BERTurk ince ayarı ayrı bir Colab defterinde yapılır (notebooks/).
"""
import csv, json, os
import numpy as np
from sklearn.dummy import DummyClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.naive_bayes import ComplementNB
from sklearn.pipeline import make_pipeline
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import f1_score, accuracy_score, confusion_matrix
from scipy.stats import binomtest

SEEDS = [0, 1, 2, 3, 4]
VERI = "data/sentetik/yorumlar.csv"


def tr_lower(s):
    return s.replace("I", "ı").replace("İ", "i").lower()


def modeller():
    return {
        "Çoğunluk sınıfı": lambda: DummyClassifier(strategy="most_frequent"),
        "TF-IDF kelime + NB": lambda: make_pipeline(
            TfidfVectorizer(preprocessor=tr_lower, ngram_range=(1, 2), sublinear_tf=True), ComplementNB()),
        "TF-IDF kelime + LR": lambda: make_pipeline(
            TfidfVectorizer(preprocessor=tr_lower, ngram_range=(1, 2), sublinear_tf=True),
            LogisticRegression(max_iter=2000, C=10)),
        "TF-IDF karakter + LR": lambda: make_pipeline(
            TfidfVectorizer(preprocessor=tr_lower, analyzer="char_wb", ngram_range=(2, 5), sublinear_tf=True),
            LogisticRegression(max_iter=2000, C=10)),
        "TF-IDF karakter + SVM": lambda: make_pipeline(
            TfidfVectorizer(preprocessor=tr_lower, analyzer="char_wb", ngram_range=(2, 5), sublinear_tf=True),
            LinearSVC(C=1.0)),
    }


def main():
    rows = list(csv.DictReader(open(VERI, encoding="utf-8")))
    X = np.array([r["metin"] for r in rows]); y = np.array([r["etiket"] for r in rows])
    etiketler = sorted(set(y.tolist()))
    sonuc, oof = {}, {}
    for ad, f in modeller().items():
        f1s, accs = [], []
        oof[ad] = {s: np.empty(len(y), dtype=object) for s in SEEDS}
        for s in SEEDS:
            for tr, te in StratifiedKFold(5, shuffle=True, random_state=s).split(X, y):
                m = f().fit(X[tr], y[tr]); p = m.predict(X[te])
                oof[ad][s][te] = p
                f1s.append(f1_score(y[te], p, average="macro", zero_division=0))
                accs.append(accuracy_score(y[te], p))
        sonuc[ad] = {"makro_f1_ort": float(np.mean(f1s)), "makro_f1_ss": float(np.std(f1s)),
                     "dogruluk_ort": float(np.mean(accs)), "dogruluk_ss": float(np.std(accs))}
        print(f"{ad:24s} makro F1 = {np.mean(f1s):.3f} ± {np.std(f1s):.3f}   doğruluk = {np.mean(accs):.3f}")

    en_iyi = max((a for a in sonuc if a != "Çoğunluk sınıfı"), key=lambda a: sonuc[a]["makro_f1_ort"])
    # kategori bazında F1 ve karışıklık matrisi (tohum 0, katman dışı tahminler)
    p0 = oof[en_iyi][0].astype(str)
    kat_f1 = dict(zip([str(e) for e in etiketler], f1_score(y, p0, labels=etiketler, average=None).round(3).tolist()))
    cm = confusion_matrix(y, p0, labels=etiketler).tolist()
    # McNemar: en iyi model vs TF-IDF kelime + LR (tohum 0)
    karsi = "TF-IDF kelime + LR" if en_iyi != "TF-IDF kelime + LR" else "TF-IDF karakter + LR"
    a = oof[en_iyi][0].astype(str) == y; b = oof[karsi][0].astype(str) == y
    n01, n10 = int((a & ~b).sum()), int((~a & b).sum())
    p_mc = binomtest(n01, n01 + n10, 0.5).pvalue if n01 + n10 else 1.0
    os.makedirs("results", exist_ok=True)
    json.dump({"modeller": sonuc, "en_iyi": en_iyi, "kategori_f1": kat_f1, "etiketler": etiketler,
               "karisiklik": cm, "mcnemar": {"karsi": karsi, "sadece_en_iyi_dogru": n01,
                                             "sadece_karsi_dogru": n10, "p": float(p_mc)},
               "n": len(y), "tohumlar": SEEDS},
              open("results/e1_sonuclar.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("En iyi:", en_iyi, kat_f1)
    print("McNemar vs", karsi, n01, n10, f"p={p_mc:.3f}")
    # en çok karışan çiftler
    ci = np.array(cm); np.fill_diagonal(ci, 0)
    for i, j in zip(*np.unravel_index(np.argsort(ci, axis=None)[::-1][:4], ci.shape)):
        print(f"  {etiketler[i]} -> {etiketler[j]}: {ci[i, j]}")


if __name__ == "__main__":
    main()
