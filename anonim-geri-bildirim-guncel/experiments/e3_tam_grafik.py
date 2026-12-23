"""E3 tam sürüm grafikleri (IEEE tek sütun genişliği)."""
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams.update({"font.size": 7, "font.family": "DejaVu Sans"})
rows = list(csv.DictReader(open("results/e3_tam_sonuclar.csv", encoding="utf-8")))
def oran(W, y, s, k):
    return next(float(r["oran"]) for r in rows if int(r["W"]) == W and r["yontem"] == y and r["senaryo"] == s and int(r["k"]) == k)

# Şekil a: k=3, W=1, yöntemlere göre
YON = ["A", "A+S", "B", "B+S"]
SEN = [("gercek", "Gerçek sorun", "#1F3864"), ("tek_kisi", "Tek kişi, çok jeton", "#C00000"), ("grup", "Koordineli grup", "#E07B39")]
fig, ax = plt.subplots(figsize=(3.45, 1.9), dpi=300)
x = np.arange(len(YON)); w = 0.26
for i, (s, ad, c) in enumerate(SEN):
    v = [oran(1, y, s, 3) * 100 for y in YON]
    b = ax.bar(x + (i - 1) * w, v, w, color=c, label=ad)
    for xi, vi in zip(x + (i - 1) * w, v):
        ax.text(xi, vi + 1.5, f"{vi:.0f}", ha="center", fontsize=5.5)
ax.set_xticks(x); ax.set_xticklabels(["A\n(jeton)", "A+S\n(jeton+benzerlik)", "B\n(kişi)", "B+S\n(kişi+benzerlik)"], fontsize=6)
ax.set_ylabel("Rapora girme oranı (%)"); ax.set_ylim(0, 92)
ax.spines[["top", "right"]].set_visible(False); ax.grid(axis="y", color="#e5e5e5", lw=0.5); ax.set_axisbelow(True)
ax.legend(fontsize=5.8, frameon=False, ncol=3, loc="upper center", bbox_to_anchor=(0.5, 1.13))
fig.tight_layout(pad=0.3); fig.savefig("results/e3_tam_yontem.png")

# Şekil b: B+S, TPR ve grup oranı - k, W
fig, ax = plt.subplots(figsize=(3.45, 2.2), dpi=300)
K = [1, 2, 3, 4, 5]
renk = {1: "#9AA5B8", 2: "#4472C4", 3: "#1F3864"}
for W in (1, 2, 3):
    ax.plot(K, [oran(W, "B+S", "gercek", k) * 100 for k in K], "-o", color=renk[W], ms=3, lw=1.2, label=f"Gerçek, W={W}")
    ax.plot(K, [oran(W, "B+S", "grup", k) * 100 for k in K], "--^", color=renk[W], ms=3, lw=1, label=f"Grup, W={W}")
ax.axvline(3, color="#888", lw=0.6, ls=":")
ax.set_xticks(K); ax.set_xlabel("Uzlaşı eşiği k  (B+S; W: birikimli pencere, ay)"); ax.set_ylabel("Rapora girme oranı (%)")
ax.set_ylim(-3, 103)
ax.spines[["top", "right"]].set_visible(False); ax.grid(axis="y", color="#e5e5e5", lw=0.5)
ax.legend(fontsize=5.2, frameon=False, ncol=3, loc="upper center", bbox_to_anchor=(0.5, 1.28))
fig.tight_layout(pad=0.3); fig.savefig("results/e3_tam_pencere.png")
print("ok")
