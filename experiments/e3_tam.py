"""
E3 (tam sürüm) - Uzlaşı eşiği, sayım yöntemi ve zaman penceresi karşılaştırması
Yapay Zekâ Destekli Anonim Çalışan Geri Bildirim ve Davranış Analiz Sistemi

Ön sürümde (e3_esik_simulasyonu.py) yalnızca jeton düzeyinde sayım vardı.
Bu sürüm dört sayım yöntemini ve birikimli zaman penceresini karşılaştırır:

  A    : jeton düzeyinde sayım (her geçerli jeton bir kaynak)
  A+S  : jeton düzeyinde sayım + benzer yorum tespiti
  B    : kişi düzeyinde sayım (bir kişi bir hedef için dönemde bir kez sayılır)
  B+S  : kişi düzeyinde sayım + benzer yorum tespiti

Senaryolar:
  gercek      : 3-8 tanık; her tanık her ay P_TANIK olasılıkla yorum yazar
  tek_kisi    : bir kişi aynı haksız iddiayı her ay 1-5 farklı jetonla yazar
  grup        : 2-5 kişilik koordineli grup her ay birer yorum yazar

Ölçütler (eşik k için):
  TPR = gerçek sorunun rapora girme oranı (yüksek olmalı)
  FPR_tek, FPR_grup = haksız iddianın rapora girme oranı (düşük olmalı)
"""
import csv
import numpy as np

R = 10_000
K = [1, 2, 3, 4, 5]
W_LIST = [1, 2, 3]           # birikimli pencere (ay)
P_TANIK = 0.6
Q_TEKRAR = 0.6               # aynı kişinin tekrar yorumunu benzerlik tespitinin yakalama olasılığı
Q_GRUP = 0.3                 # grup üyesinin yorumunu benzerlik tespitinin yakalama olasılığı
SEED = 42


def gercek(rng, yontem, W):
    m = rng.integers(3, 9)
    # her tanığın W ay boyunca yazdığı yorum sayısı
    yazdi = rng.binomial(W, P_TANIK, size=m)
    if yontem in ("A", "A+S"):
        return int(yazdi.sum())          # her yorum ayrı jeton
    return int((yazdi > 0).sum())        # kişi düzeyinde: en az bir yorum yazan tanık


def tek_kisi(rng, yontem, W):
    # her ay 1-5 jeton kullanır
    n = int(rng.integers(1, 6, size=W).sum())
    if yontem == "A":
        return n
    if yontem == "A+S":
        return 1 + int(rng.binomial(n - 1, 1 - Q_TEKRAR))
    return 1                              # B ve B+S: kişi bir kez sayılır


def grup(rng, yontem, W):
    g = int(rng.integers(2, 6))
    if yontem == "A":
        return g * W
    if yontem == "B":
        return g
    if yontem == "A+S":
        n = g * W
        return 1 + int(rng.binomial(n - 1, 1 - Q_GRUP))
    # B+S: ilk üye hiç birleştirilmez; diğer üyelerin W yorumunun hepsi
    # benzer bulunursa o üye sayılmaz
    kalan = rng.random((g - 1, W)) >= Q_GRUP
    return 1 + int(kalan.any(axis=1).sum())


SENARYO = {"gercek": gercek, "tek_kisi": tek_kisi, "grup": grup}
YONTEM = ["A", "A+S", "B", "B+S"]


def calistir():
    rng = np.random.default_rng(SEED)
    satirlar = []
    for W in W_LIST:
        for y in YONTEM:
            for s, f in SENARYO.items():
                say = np.array([f(rng, y, W) for _ in range(R)])
                for k in K:
                    p = float((say >= k).mean())
                    ci = 1.96 * np.sqrt(p * (1 - p) / R)
                    satirlar.append({"W": W, "yontem": y, "senaryo": s, "k": k,
                                     "oran": round(p, 4), "ci95": round(ci, 4)})
    return satirlar


def duyarlilik():
    """B+S, k=3, W=1 ve W=3 için TPR'nin P_TANIK'a duyarlılığı."""
    global P_TANIK
    eski, out = P_TANIK, []
    for p in [0.3, 0.4, 0.5, 0.6, 0.7, 0.8]:
        P_TANIK = p
        for W in (1, 3):
            rng = np.random.default_rng(SEED)
            say = np.array([gercek(rng, "B+S", W) for _ in range(R)])
            out.append({"p_tanik": p, "W": W, "tpr_k3": round(float((say >= 3).mean()), 4)})
    P_TANIK = eski
    return out


if __name__ == "__main__":
    import os
    os.makedirs("results", exist_ok=True)
    sat = calistir()
    with open("results/e3_tam_sonuclar.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(sat[0]))
        w.writeheader(); w.writerows(sat)
    d = duyarlilik()
    with open("results/e3_tam_duyarlilik.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(d[0]))
        w.writeheader(); w.writerows(d)
    # özet: k=3
    print("k = 3 için rapora girme oranları (%)")
    print(f"{'W':>2} {'yöntem':6} {'gerçek':>8} {'tek kişi':>9} {'grup':>7}")
    for W in W_LIST:
        for y in YONTEM:
            r = {x["senaryo"]: x["oran"] for x in sat if x["W"] == W and x["yontem"] == y and x["k"] == 3}
            print(f"{W:>2} {y:6} {r['gercek']*100:8.1f} {r['tek_kisi']*100:9.1f} {r['grup']*100:7.1f}")
    print("Duyarlılık (B+S, k=3):", d)
