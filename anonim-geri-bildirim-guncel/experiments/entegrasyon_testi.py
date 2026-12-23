"""
Bileşen entegrasyon testi: sınıflandırıcı (E1) + kişi düzeyinde uzlaşı eşiği (E3)
50 kişilik simüle kurumda birlikte çalıştırılır.

Her tekrarda: 10 hedefte gerçek sorun (3-8 tanık, her ay 0,6 olasılıkla yorum),
5 hedefte tek kişilik haksız iddia (ayda 1-5 yorum), ayrıca her çalışan her ay
0,5 olasılıkla rastgele bir kişi hakkında rastgele kategoride bir yorum yazar.
Yorum metinleri veri setinden çekilir. 'model' etiketleri, yorumun eğitimde
kullanılmadığı katmandaki tahmindir (TF-IDF karakter + LR, tohum 0).
Benzer yorum tespiti ve LLM adımları bu teste dahil DEĞİLDİR.
"""
import csv, json, sys
import numpy as np
from sklearn.model_selection import StratifiedKFold
sys.path.insert(0, "experiments")
from e1_siniflandirma import modeller

R, N, KE = 1000, 50, 3
rows = list(csv.DictReader(open("data/sentetik/yorumlar.csv", encoding="utf-8")))
X = np.array([r["metin"] for r in rows]); y = np.array([r["etiket"] for r in rows])
kat = sorted(set(y.tolist())); idx = {k: np.where(y == k)[0] for k in kat}
OLUMSUZ = [k for k in kat if k != "olumlu"]
tahmin = np.empty(len(y), dtype=object)
for tr, te in StratifiedKFold(5, shuffle=True, random_state=0).split(X, y):
    tahmin[te] = modeller()["TF-IDF karakter + LR"]().fit(X[tr], y[tr]).predict(X[te])


def tekrar(rng, W):
    hedef = rng.permutation(N)
    gercek = [(int(h), OLUMSUZ[rng.integers(5)]) for h in hedef[:10]]
    haksiz = [(int(h), OLUMSUZ[rng.integers(5)]) for h in hedef[10:15]]
    yorum = []                                         # (yazar, hedef, yorum indeksi)
    yaz = lambda a, h, k: yorum.append((int(a), h, rng.choice(idx[k])))
    for h, k in gercek:
        tan = rng.choice([i for i in range(N) if i != h], rng.integers(3, 9), replace=False)
        for _ in range(W):
            for a in tan:
                if rng.random() < .6: yaz(a, h, k)
    for h, k in haksiz:
        a = rng.choice([i for i in range(N) if i != h])
        for _ in range(W):
            for _ in range(rng.integers(1, 6)): yaz(a, h, k)
    for _ in range(W):
        for a in range(N):
            if rng.random() < .5:
                h = int(rng.integers(N - 1)); h += h >= a
                yaz(a, h, kat[rng.integers(6)])
    out = {}
    for ad, et in (("dogru_etiket", y), ("model", tahmin)):
        kay = {}
        for a, h, i in yorum: kay.setdefault((h, et[i]), set()).add(a)
        rapor = {b for b, s in kay.items() if len(s) >= KE and b[1] != "olumlu"}
        out[ad] = (sum(b in rapor for b in gercek) / 10, sum(b in rapor for b in haksiz) / 5,
                   len(rapor - set(gercek) - set(haksiz)))
    return out


sonuc = []
for W in (1, 3):
    rng = np.random.default_rng(42)
    t = [tekrar(rng, W) for _ in range(R)]
    for ad in ("dogru_etiket", "model"):
        m = np.array([x[ad] for x in t]).mean(0)
        sonuc.append({"W": W, "etiket": ad, "gercek_yakalanan": round(m[0], 4),
                      "tek_kisi_rapora_giren": round(m[1], 4), "yanlis_baslik_rapor_basina": round(m[2], 3)})
json.dump(sonuc, open("results/entegrasyon.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
for s in sonuc: print(s)
