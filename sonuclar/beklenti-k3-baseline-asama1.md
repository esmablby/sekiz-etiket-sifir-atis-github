# Beklenti Kapısı — kuyruk `k3-baseline` aşama 1 → **GEÇTİ**
*2026-10-18 01:46* · metrik `val_acc_ort` (max) · beklenti: `k3-baseline.beklenti.json` · 2 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| baseline_setfit | 1 | 0.85 | 0.85 | 230.8 |
| baseline_llm0 | 1 | 0.7875 | 0.7875 | 249.7 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | aralik | baseline_setfit: ort 0.85 ∈ [0.0, 1.0] (metrik tanımı gereği [0,1]) |
| 🟢 OK | aralik | baseline_llm0: ort 0.7875 ∈ [0.0, 1.0] (metrik tanımı gereği [0,1]) |
| 🟢 OK | min_kosum | 2 başarılı koşum (en az 2) |
