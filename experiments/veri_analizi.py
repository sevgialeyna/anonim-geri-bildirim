"""Kurgusal veri setinin betimsel analizi: uzunluk ve ayırt edici kelimeler."""
import csv, json, re
from collections import Counter, defaultdict
import numpy as np

rows = list(csv.DictReader(open("data/sentetik/yorumlar.csv", encoding="utf-8")))
kel = lambda s: re.findall(r"[^\W\d_]+", s.replace("I", "ı").replace("İ", "i").lower())
g = defaultdict(list)
for r in rows:
    g[r["etiket"]].append(kel(r["metin"]))
df = {e: Counter(w for t in ts for w in set(t)) for e, ts in g.items()}
out = {}
for e, ts in g.items():
    n = [len(t) for t in ts]
    skor = {}
    for w, c in df[e].items():
        if c >= 4 and len(w) > 2:
            diger = sum(df[o][w] for o in df if o != e)
            skor[w] = ((c + .5) / (len(ts) + 1)) / ((diger + .5) / (len(rows) - len(ts) + 1))
    top = sorted(skor, key=lambda w: -skor[w])[:4]
    out[e] = {"n": len(ts), "ort_kelime": round(float(np.mean(n)), 1), "min": min(n), "maks": max(n),
              "ayirt_edici": [[w, df[e][w], sum(df[o][w] for o in df if o != e)] for w in top]}
out["toplam"] = {"n": len(rows), "ort_kelime": round(float(np.mean([len(kel(r["metin"])) for r in rows])), 1)}
json.dump(out, open("results/veri_analizi.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
for k, v in out.items(): print(k, v)
