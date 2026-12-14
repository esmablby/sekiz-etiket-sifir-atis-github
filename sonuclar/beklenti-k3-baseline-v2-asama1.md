# Beklenti Kapısı — kuyruk `k3-baseline-v2` aşama 1 → **GEÇTİ**
*2026-10-18 02:36* · metrik `val_acc_ort` (max) · beklenti: `k3-baseline-v2.beklenti.json` · 2 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| baseline_setfit | 1 | 0.8 | 0.8 | 249.0 |
| baseline_llm0 | 1 | 0.7 | 0.7 | 240.9 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | aralik | baseline_setfit: ort 0.8 ∈ [0.0, 1.0] (metrik tanımı gereği [0,1]) |
| 🟢 OK | aralik | baseline_llm0: ort 0.7 ∈ [0.0, 1.0] (metrik tanımı gereği [0,1]) |
| 🟢 OK | min_kosum | 2 başarılı koşum (en az 2) |
