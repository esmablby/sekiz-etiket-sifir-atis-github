# Beklenti Kapısı — kuyruk `k3-baseline-v2` aşama 2 → **GEÇTİ**
*2026-10-18 03:16* · metrik `val_acc_ort` (max) · beklenti: `k3-baseline-v2.beklenti.json` · 2 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| baseline_setfit | 1 | 0.8319 | 0.8319 | 1664.6 |
| baseline_llm0 | 1 | 0.6975 | 0.6975 | 766.2 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | kollar_farkli | kollar birbirinden farklı |
| 🟢 OK | min_kosum | 2 başarılı koşum (en az 2) |
| 🟢 OK | aralik | baseline_setfit: ort 0.8319 ∈ [0.0, 1.0] (metrik tanımı gereği [0,1]) |
| 🟢 OK | aralik | baseline_llm0: ort 0.6975 ∈ [0.0, 1.0] (metrik tanımı gereği [0,1]) |
| 🟢 OK | ikincil_aralik | baseline_setfit/s0 val_acc_sst2=0.806 ∈ [0.572,0.95] |
| 🟢 OK | ikincil_aralik | baseline_llm0/s0 val_acc_sst2=0.77 ∈ [0.572,0.95] |
| 🟢 OK | ikincil_aralik | baseline_setfit/s0 val_acc_cr=0.8937 ∈ [0.691,0.93] |
| 🟢 OK | ikincil_aralik | baseline_llm0/s0 val_acc_cr=0.79 ∈ [0.691,0.93] |
| 🟢 OK | ikincil_aralik | baseline_setfit/s0 val_acc_trec=0.768 ∈ [0.282,0.974] |
| 🟢 OK | ikincil_aralik | baseline_llm0/s0 val_acc_trec=0.63 ∈ [0.282,0.974] |
| 🟢 OK | ikincil_aralik | baseline_setfit/s0 val_acc_agnews=0.86 ∈ [0.3,0.938] |
| 🟢 OK | ikincil_aralik | baseline_llm0/s0 val_acc_agnews=0.6 ∈ [0.3,0.938] |
| 🟢 OK | ikincil_aralik | baseline_setfit/s0 setfit_val_acc_cr=0.8937 ∈ [0.847,0.93] |
| 🟢 OK | ikincil_aralik | baseline_setfit/s0 setfit_val_acc_agnews=0.86 ∈ [0.772,0.879] |
| 🟢 OK | ikincil_aralik | baseline_setfit/s0 val_cogunluk_orani_sst2=0.64 ∈ [0.0,0.9] |
| 🟢 OK | ikincil_aralik | baseline_llm0/s0 val_cogunluk_orani_sst2=0.71 ∈ [0.0,0.9] |
| 🟢 OK | ikincil_aralik | baseline_setfit/s0 val_cogunluk_orani_cr=0.608 ∈ [0.0,0.9] |
| 🟢 OK | ikincil_aralik | baseline_llm0/s0 val_cogunluk_orani_cr=0.57 ∈ [0.0,0.9] |
| 🟢 OK | ikincil_aralik | baseline_setfit/s0 val_cogunluk_orani_trec=0.22 ∈ [0.0,0.9] |
| 🟢 OK | ikincil_aralik | baseline_llm0/s0 val_cogunluk_orani_trec=0.34 ∈ [0.0,0.9] |
| 🟢 OK | ikincil_aralik | baseline_setfit/s0 val_cogunluk_orani_agnews=0.276 ∈ [0.0,0.9] |
| 🟢 OK | ikincil_aralik | baseline_llm0/s0 val_cogunluk_orani_agnews=0.63 ∈ [0.0,0.9] |
| 🟢 OK | ikincil_aralik | baseline_llm0/s0 determinizm_ayni_tahmin=1 ∈ [1.0,1.0] |
