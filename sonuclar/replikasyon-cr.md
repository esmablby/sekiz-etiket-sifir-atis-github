# Replikasyon Kapısı — YEŞİL
*2026-10-18 06:17* · metrik `val_acc_cr` (yüksek iyi)

| | değer |
|---|---|
| Literatür değeri/aralığı | 0.885 – 0.896 |
| Kaynak | Tunstall vd. 2022 arXiv:2209.11055 Tablo 2 (SetFit_MPNet N=8, 10 bölme, 88.5±1.9) / Pauli vd. 2023 EMNLP Tablo 2 (20 tekrar, 89.6±1.5) |
| Tolerans (mutlak) | ±0.017 → kabul aralığı [0.868, 0.913] |
| Bizim baseline (baseline_setfit) | **0.887 ± 0.0091** (n=5 seed: 0, 1, 2, 3, 4) |
| Seed değerleri | 0.8937, 0.8771, 0.8937, 0.8771, 0.8937 |

**Karar:** YEŞİL — Baseline literatür aralığını tolerans içinde tekrarlıyor. Manipülasyon fazı açılabilir.

Bu tablo makalenin Deneysel Kurulum bölümüne "baseline replikasyonu" olarak girer
(literatür değeri `kaynak: literatur` etiketiyle evidence.json'a alınır).
