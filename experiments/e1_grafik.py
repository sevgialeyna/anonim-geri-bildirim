"""E1 karışıklık matrisi (IEEE tek sütun)."""
import json
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
plt.rcParams.update({"font.size": 6.5, "font.family": "DejaVu Sans"})
r = json.load(open("results/e1_sonuclar.json", encoding="utf-8"))
AD = {"dislama": "Dışlama", "iletisim": "İletişim/\nsaygı", "is_birligi": "İş birliği",
      "is_yuku": "İş yükü/\nbaskı", "mobbing": "Mobbing\nşüphesi", "olumlu": "Olumlu"}
et = r["etiketler"]; cm = np.array(r["karisiklik"])
fig, ax = plt.subplots(figsize=(3.3, 2.9), dpi=300)
ax.imshow(cm, cmap="Blues", vmin=0, vmax=50)
for i in range(len(et)):
    for j in range(len(et)):
        ax.text(j, i, cm[i, j], ha="center", va="center", fontsize=6.5, color="white" if cm[i, j] > 28 else "#222")
ax.set_xticks(range(len(et))); ax.set_xticklabels([AD[e] for e in et], fontsize=5.6)
ax.set_yticks(range(len(et))); ax.set_yticklabels([AD[e] for e in et], fontsize=5.6)
ax.set_xlabel("Tahmin"); ax.set_ylabel("Gerçek etiket")
fig.tight_layout(pad=0.3); fig.savefig("results/e1_karisiklik.png")
