# Replikasyon Kapısı — YEŞİL
*2026-10-18 06:17* · metrik `val_acc_agnews` (yüksek iyi)

| | değer |
|---|---|
| Literatür değeri/aralığı | 0.828 – 0.829 |
| Kaynak | Tunstall vd. 2022 arXiv:2209.11055 Tablo 2 (SetFit_MPNet N=8, 10 bölme, 82.9±2.8) / Pauli vd. 2023 EMNLP Tablo 2 (20 tekrar, 82.8±2.4) |
| Tolerans (mutlak) | ±0.025 → kabul aralığı [0.803, 0.854] |
| Bizim baseline (baseline_setfit) | **0.8468 ± 0.0332** (n=5 seed: 0, 1, 2, 3, 4) |
| Seed değerleri | 0.86, 0.802, 0.878, 0.822, 0.872 |

**Karar:** YEŞİL — Baseline literatür aralığını tolerans içinde tekrarlıyor. Manipülasyon fazı açılabilir.

Bu tablo makalenin Deneysel Kurulum bölümüne "baseline replikasyonu" olarak girer
(literatür değeri `kaynak: literatur` etiketiyle evidence.json'a alınır).
