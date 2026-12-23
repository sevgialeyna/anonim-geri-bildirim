"""Bildiri için sistem mimarisi şekli (IEEE tek sütun)."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

plt.rcParams.update({"font.size": 6.2, "font.family": "DejaVu Sans"})
fig, ax = plt.subplots(figsize=(3.45, 4.1), dpi=300)
ax.set_xlim(0, 100); ax.set_ylim(0, 120); ax.axis("off")

def kutu(x, y, w, h, metin, fc="#FFFFFF", ec="#1F3864", fs=5.1, bold=False, lw=0.8):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4,rounding_size=1.5", fc=fc, ec=ec, lw=lw))
    ax.text(x + w / 2, y + h / 2, metin, ha="center", va="center", fontsize=fs, weight="bold" if bold else "normal")

def ok(x1, y1, x2, y2, metin=None, ls="-", dx=1.5):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=6, lw=0.8, color="#333", linestyle=ls))
    if metin:
        ax.text((x1 + x2) / 2 + dx, (y1 + y2) / 2, metin, fontsize=5.2, color="#444", va="center")

# bölgeler
ax.add_patch(FancyBboxPatch((1, 88), 44, 29, boxstyle="round,pad=0.4,rounding_size=2", fc="#EEF2F8", ec="#9AA5B8", lw=0.6, ls="--"))
ax.text(3, 114.5, "KİMLİK BÖLGESİ", fontsize=5.0, weight="bold", color="#1F3864")
ax.add_patch(FancyBboxPatch((55, 88), 44, 29, boxstyle="round,pad=0.4,rounding_size=2", fc="#FDF1E8", ec="#E0A070", lw=0.6, ls="--"))
ax.text(57, 114.5, "ANONİM BÖLGE", fontsize=5.0, weight="bold", color="#A0522D")

kutu(5, 101, 36, 9, "Çalışan girişi (SSO)\nüyelik doğrulama")
kutu(5, 90, 36, 8, "Jeton servisi\n(kör imza)")
ok(23, 101, 23, 98.6)
kutu(57, 101, 40, 9, "Yorum API\n(kimliksiz, gün düzeyi zaman)")
kutu(59, 90, 36, 8, "Yorum deposu\n+ (kişi, hedef) etiketi")
ok(77, 101, 77, 98.6)
ok(41.5, 94, 58.5, 101.5)
ax.text(43.5, 89.5, "imzalı jeton", fontsize=4.6, color="#444")
ax.text(2, 84.6, "İki bölge arasında ortak tanımlayıcı yok", ha="left", fontsize=4.6, style="italic", color="#555")

# analiz hattı
ax.add_patch(FancyBboxPatch((1, 15), 98, 66, boxstyle="round,pad=0.4,rounding_size=2", fc="#F7F7F7", ec="#BBBBBB", lw=0.6))
ax.text(3, 78, "AY SONU ANALİZ HATTI", fontsize=5.0, weight="bold", color="#333")
adimlar = [
    ("1  Zararlı içerik filtresi", "hakaret, küfür, özel hayat"),
    ("2  Kategori sınıflandırma", "6 davranış sınıfı"),
    ("3  Benzer / koordineli yorum tespiti", "Sentence-BERT + kümeleme"),
    ("4  Kişi düzeyinde uzlaşı eşiği", "≥ k ayrı kişi, W aylık pencere"),
    ("5  Yeniden yazım ve kaynaklı özet", "LLM, cümle → kaynak yorum"),
    ("6  Olgusal tutarlılık kontrolü", "NLI; desteksiz cümle atılır"),
]
y = 69
for i, (a, b) in enumerate(adimlar):
    kutu(5, y, 52, 7, a, fc="#FFFFFF", fs=5.0, bold=True)
    ax.text(60, y + 3.5, b, fontsize=4.7, va="center", color="#444")
    if i < len(adimlar) - 1:
        ok(31, y - 0.6, 31, y - 2.9)
    y -= 10
ok(77, 89.4, 57.8, 72.5, None, ls="--")
kutu(18, 2, 64, 9, "Yönetici raporu: kişi başına görüşme başlıkları\n(ham yorum yok, otomatik karar yok)", fc="#1F3864", ec="#1F3864", fs=5.0)
ax.texts[-1].set_color("white")
ok(31, 18.4, 40, 11.6)
fig.savefig("docs/mimari.png", bbox_inches="tight", pad_inches=0.02)
print("ok")
