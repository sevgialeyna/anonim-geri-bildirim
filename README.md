# Yapay Zekâ Destekli Anonim Çalışan Geri Bildirim ve Davranış Analiz Sistemi

İstanbul Sağlık ve Teknoloji Üniversitesi · Bilgisayar Mühendisliği · Araştırma Çalışması (Güz 2026-2027)
Sevgi Aleyna Seyitoğlu (220601011) · Danışman: Kemal Çağrı Serdaroğlu

Çalışanların birbirleri hakkında yazdığı anonim Türkçe yorumlardan, kişi başına aylık görüşme
başlıkları üreten ve karalamaya dayanıklı olacak şekilde tasarlanan bir sistemin deney kodları.

## Kurulum
```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install numpy scipy scikit-learn matplotlib
```

## Deneyler
| Kod | Deney | Betik | Çıktı |
|---|---|---|---|
| E3 (ön sürüm) | Uzlaşı eşiği, jeton düzeyinde sayım | `experiments/e3_esik_simulasyonu.py` | `results/e3_sonuclar.csv` |
| E3 (tam sürüm) | Jeton ve kişi düzeyinde sayım, benzerlik tespiti, birikimli pencere | `experiments/e3_tam.py` | `results/e3_tam_*.csv`, `results/e3_tam_*.png` |
| E1 | Davranış kategorisi sınıflandırma (TF-IDF referans modeller) | `experiments/e1_siniflandirma.py` | `results/e1_sonuclar.json`, `results/e1_karisiklik.png` |
| Veri analizi | Betimsel istatistikler | `experiments/veri_analizi.py` | `results/veri_analizi.json` |
| Entegrasyon | Sınıflandırıcı + uzlaşı eşiği, 50 kişilik simüle kurum | `experiments/entegrasyon_testi.py` | `results/entegrasyon.json` |
| E1 (BERTurk) | BERTurk ince ayarı (Google Colab, GPU) | `notebooks/e1_berturk_colab.ipynb` | `results/e1_berturk.json` |

```bash
python data/sentetik/yorumlar_kaynak.py      # data/sentetik/yorumlar.csv
python experiments/e3_tam.py
python experiments/e3_tam_grafik.py
python experiments/e1_siniflandirma.py
python experiments/e1_grafik.py
python experiments/veri_analizi.py
python experiments/entegrasyon_testi.py
python docs/mimari_sekil.py                  # bildiri mimari şekli
```

## Veri
`data/sentetik/yorumlar.csv`: 6 kategoride (iş yükü/baskı, iş birliği, iletişim/saygı,
dışlama/izolasyon, mobbing şüphesi, olumlu davranış) 50'şer, toplam 300 kurgusal Türkçe yorum.
Yorumlar etiket şemasına göre bir büyük dil modeli (Claude) yardımıyla üretilmiştir; gerçek kişi veya kurum verisi içermez.

## Klasörler
- `data/` – kurgusal veri
- `experiments/` – deney betikleri
- `results/` – deney çıktıları
- `notebooks/` – Colab defterleri
- `docs/` – şekiller ve tasarım belgeleri
- `src/` – prototip modülleri (geliştirme aşamasında)
