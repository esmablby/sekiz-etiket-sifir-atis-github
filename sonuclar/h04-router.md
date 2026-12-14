# H04 — güven-kaskadı router (q=0.10, etiketsiz) · ölçüm raporu

Kaynak: `runs/*_H04_router_q10_s{0..4}` (kuyruk `tur2-h04-v2`, aşama 3), betik `varyantlar/H04_router/h04_rapor.py`. Karar bu raporda VERİLMEZ (tahlilci/şef). Tüm sayılar validation; test açılmadı.

## 1. Ana sonuç (seed-eşli, Δ_k = H04_k − SF_k, val_acc_ort)

| k | run | SF_k | H04_k | Δ_k (puan) | oracle_k | boşluk yakalama | LLM_k (H01) |
|---|---|---|---|---|---|---|---|
| 0 | `20261018-200330_H04_router_q10_s0` | 0.8319 | 0.8306 | -0.13 | 0.9019 | -0.019 | 0.7920 |
| 1 | `20261018-200330_H04_router_q10_s1` | 0.8298 | 0.8406 | +1.08 | 0.9214 | +0.118 | 0.7906 |
| 2 | `20261018-200331_H04_router_q10_s2` | 0.8594 | 0.8694 | +1.00 | 0.9325 | +0.137 | 0.7961 |
| 3 | `20261018-200331_H04_router_q10_s3` | 0.8328 | 0.8313 | -0.15 | 0.9084 | -0.020 | 0.7938 |
| 4 | `20261018-200332_H04_router_q10_s4` | 0.8639 | 0.8603 | -0.37 | 0.9224 | -0.063 | 0.7876 |

- H04 val_acc_ort **0.8464 ± 0.0176** (n=5) · SF 0.8436 ± 0.0166 · **ort Δ = +0.29 puan** (std 0.70; eşli t=0.92, p=0.408; Wilcoxon p=0.812)
- Öldürme kuralı girdileri (karar değil): (i) ort Δ = +0.0029 vs eşik +0.005 → ≤ eşik; (ii) Δ_k ≤ 0 olan seed: 3/5 (eşik ≥3/5); (iii) altyapı: q=0/q=1 özdeşlik tüm k'da GEÇTİ (max |q0−SF| = 0.0e+00, max |q1−H01| = 0.0e+00).
- Beklenen (kart): ort Δ +0.2…+1.4 (merkez +0.6). İNCELE/KIRMIZI eşikleri: oracle ihlali 0, sağlık bandı ihlali 0, max seed-başı set Δ +2.40 (İNCELE > +8.0).

## 2. Set bazında (seed ortalaması)

| set | SF | H04 | Δ ort (puan) | Δ_k (s0..s4) | kart beklentisi | oracle | eşik t (s0..s4) |
|---|---|---|---|---|---|---|---|
| sst2 | 0.8740 | 0.8832 | +0.92 | +2.40, +0.00, +2.00, +0.00, +0.20 | +0.3…+1.5 | 0.9448 | 0.700, 0.713, 0.647, 0.614, 0.748 |
| cr | 0.8870 | 0.8797 | -0.73 | -2.33, +0.33, +0.00, -1.00, -0.66 | −1.0…+0.3 | 0.9508 | 0.705, 0.865, 0.769, 0.791, 0.711 |
| trec | 0.7664 | 0.7692 | +0.28 | +0.40, +1.60, +1.00, -1.20, -0.40 | −0.5…+0.7 | 0.8520 | 0.495, 0.441, 0.523, 0.536, 0.523 |
| agnews | 0.8468 | 0.8536 | +0.68 | -1.00, +2.40, +1.00, +1.60, -0.60 | +0.5…+3.0 | 0.9216 | 0.553, 0.589, 0.601, 0.492, 0.543 |

## 3. Yanlış-seçim tablosu (devredilen örnekler, 5 seed toplamı)

| set | devir (5×) | SF✓L✓ | SF✓L✗ (zararlı) | SF✗L✓ (yararlı) | SF✗L✗ | isabet = yararlı/(yararlı+zararlı) | dilimde SF acc | dilimde LLM acc | LLM≠SF |
|---|---|---|---|---|---|---|---|---|---|
| sst2 | 250 | 129 | 31 | 54 | 36 | 0.635 | 0.640 | 0.732 | 85 |
| cr | 150 | 52 | 45 | 34 | 19 | 0.430 | 0.647 | 0.573 | 79 |
| trec | 250 | 63 | 49 | 56 | 82 | 0.533 | 0.448 | 0.476 | 151 |
| agnews | 250 | 93 | 39 | 56 | 62 | 0.589 | 0.528 | 0.596 | 118 |

Eşik sınırında eşit skor (SF skorları 6 haneye yuvarlı): sst2 1:0/1:0/1:0/1:0/1:0; cr 1:0/1:0/1:0/1:0/1:0; trec 1:0/1:0/1:0/1:0/1:0; agnews 1:0/1:0/1:0/1:0/1:0 (eşit toplam:dışarıda kalan, s0..s4).

## 4. Ablasyonlar (ön-kayıtlı; seçimde kullanılmaz)

| kol | val_acc_ort (ort ± std) | Δ vs SF (puan) | SST-2 | CR | TREC | AG | not |
|---|---|---|---|---|---|---|---|
| SF (ebeveyn) | 0.8436 ± 0.0166 | +0.00 | 0.8740 | 0.8870 | 0.7664 | 0.8468 | |
| **H04 ana (q=0.10, kalibre H01_k)** | 0.8464 ± 0.0176 | +0.29 | 0.8832 | 0.8797 | 0.7692 | 0.8536 | LLM çağrı oranı 0.10 |
| A1 ham LLM0 bileşeni, q=0.10 | 0.8402 ± 0.0189 | -0.34 | 0.8768 | 0.8771 | 0.7712 | 0.8356 | kalibrasyonun router'a katkısı |
| A3 yüzdelik-karşılaştırma (parametresiz) | 0.8493 ± 0.0153 | +0.57 | 0.9028 | 0.8870 | 0.7408 | 0.8664 | LLM %100 çağrılır |
| A5 önsel U2000 (deterministik), q=0.10 | 0.8466 ± 0.0172 | +0.31 | 0.8832 | 0.8817 | 0.7688 | 0.8528 | eşleşme duyarlılığı |
| A4 etiketli-dev referansı (2-kat, 20 bölme) | 0.8496 ± 0.0107 | +0.60 | 0.8836 | 0.8806 | 0.7660 | 0.8681 | **8 etiket önermesi DIŞI, leaderboard'a girmez** |
| A6 oracle (SF_k ∨ H01_k) | 0.9173 ± 0.0122 | +7.37 | 0.9448 | 0.9508 | 0.8520 | 0.9216 | tavan |
| ref: LLM-kal tek başına (H01_k) | 0.7920 ± 0.0032 | -5.15 | 0.8600 | 0.8246 | 0.6288 | 0.8548 |  |
| ref: LLM ham tek başına | 0.6988 ± 0.0000 | -14.47 | 0.7780 | 0.8073 | 0.6380 | 0.5720 |  |
| ref: LLM U2000 tek başına | 0.7933 ± 0.0000 | -5.03 | 0.8600 | 0.8272 | 0.6320 | 0.8540 |  |

- A3: ayrışan örnek (LLM-kal ≠ SF) ort/set: sst2 77.8 (LLM seçilen 33.2), cr 57.2 (LLM seçilen 28.4), trec 190.6 (LLM seçilen 97.4), agnews 77.6 (LLM seçilen 38.2)
- A4: seçilen q ortalaması: sst2 0.201, cr 0.084, trec 0.082, agnews 0.202; seçim başına kullanılan etiket ≈ sst2 249, cr 150, trec 249, agnews 248 (her yarım için; iki kat → val'in tamamı etiketli kullanılır).

### A2 kapsama eğrisi (val_acc_ort, 5 seed ort; Δ vs SF puan)

| q | kalibre bileşen | Δ | ham bileşen | Δ |
|---|---|---|---|---|
| 0.00 | 0.8436 | +0.00 | 0.8436 | +0.00 |
| 0.05 | 0.8460 | +0.24 | 0.8414 | -0.22 |
| 0.10 | 0.8464 | +0.29 | 0.8402 | -0.34 |
| 0.15 | 0.8468 | +0.32 | 0.8359 | -0.77 |
| 0.20 | 0.8454 | +0.18 | 0.8306 | -1.30 |
| 0.25 | 0.8452 | +0.16 | 0.8257 | -1.78 |
| 0.30 | 0.8451 | +0.15 | 0.8209 | -2.27 |
| 0.40 | 0.8361 | -0.74 | 0.8039 | -3.96 |
| 0.50 | 0.8257 | -1.79 | 0.7852 | -5.84 |
| 1.00 | 0.7920 | -5.15 | 0.6988 | -14.47 |

Set bazında kalibre eğri (Δ puan, 5 seed ort):

| q | sst2 | cr | trec | agnews |
|---|---|---|---|---|
| 0.05 | +0.60 | -0.27 | +0.16 | +0.48 |
| 0.10 | +0.92 | -0.73 | +0.28 | +0.68 |
| 0.15 | +1.12 | -0.86 | +0.04 | +1.00 |
| 0.20 | +1.16 | -1.26 | -0.28 | +1.12 |
| 0.25 | +1.36 | -1.40 | -0.80 | +1.48 |
| 0.30 | +1.24 | -1.26 | -1.12 | +1.76 |
| 0.40 | +0.52 | -2.33 | -2.64 | +1.48 |
| 0.50 | +0.32 | -2.99 | -5.72 | +1.24 |
| 1.00 | -1.40 | -6.25 | -13.76 | +0.80 |

## 5. Kalibrasyon ve tahmin dağılımı (5 seed ort; yön ön-kayıtlı değil)

| set | ECE SF | ECE H04 | TV SF | TV H04 |
|---|---|---|---|---|
| sst2 | 0.0431 | 0.0374 | 0.0540 | 0.0608 |
| cr | 0.0410 | 0.0539 | 0.0611 | 0.0472 |
| trec | 0.0673 | 0.0910 | 0.0956 | 0.0864 |
| agnews | 0.0487 | 0.0336 | 0.0692 | 0.0640 |

### Alt grup recall (5 seed ort)

| sınıf | SF | H04 | Δ (puan) |
|---|---|---|---|
| sst2_negative | 0.9079 | 0.9364 | +2.85 |
| sst2_positive | 0.8429 | 0.8345 | -0.84 |
| cr_negative | 0.8222 | 0.8722 | +5.00 |
| cr_positive | 0.9233 | 0.8839 | -3.94 |
| trec_description and abstract concepts | 0.6093 | 0.6374 | +2.80 |
| trec_entities | 0.6776 | 0.6638 | -1.38 |
| trec_abbreviation | 0.8000 | 0.8000 | +0.00 |
| trec_human beings | 0.8071 | 0.7912 | -1.59 |
| trec_numeric values | 0.8950 | 0.9250 | +3.00 |
| trec_locations | 0.9237 | 0.9158 | -0.79 |
| agnews_World | 0.8912 | 0.9104 | +1.92 |
| agnews_Sports | 0.9808 | 0.9808 | +0.00 |
| agnews_Business | 0.7952 | 0.8112 | +1.60 |
| agnews_Sci/Tech | 0.7200 | 0.7120 | -0.80 |

## 6. Maliyet (M7; ebeveyn metrics'lerinden, ms/örnek, CPU i7-1165G7)

| set | SF | LLM-tek (H01/LLM0) | H04 router = SF + 0.10×LLM | router / LLM-tek | A3 (SF + LLM) |
|---|---|---|---|---|---|
| sst2 | 34.0 | 1456.1 | 179.6 | 0.123 | 1490.1 |
| cr | 36.8 | 1557.0 | 192.0 | 0.123 | 1593.8 |
| trec | 17.7 | 2206.7 | 238.3 | 0.108 | 2224.4 |
| agnews | 83.1 | 1925.6 | 275.6 | 0.143 | 2008.6 |

- LLM çağrı oranı 0.1; tek seferlik kalibrasyon: set başına 400 LLM çağrısı (U_k), toplam ≈ 2831 s (4 set). Son-işlem süresi/koşum ≈ 0.11 s. Yeni LLM/SF çıkarımı yapılmadı.
- LLM bileşeni statüsü: H01 İNCELE-teşhisli (e) başarısız; beyanla kullanıldı.

