# Beklenti Kapısı — kuyruk `k3-baseline` aşama 2 → **İHLAL — BÜYÜK KOŞUMA GEÇİLMEZ**
*2026-10-18 02:27* · metrik `val_acc_ort` (max) · beklenti: `k3-baseline.beklenti.json` · 2 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| baseline_setfit | 1 | 0.8319 | 0.8319 | 1654.0 |
| baseline_llm0 | 1 | 0.72 | 0.72 | 765.6 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | kollar_farkli | kollar birbirinden farklı |
| 🟢 OK | min_kosum | 2 başarılı koşum (en az 2) |
| 🟢 OK | aralik | baseline_setfit: ort 0.8319 ∈ [0.0, 1.0] (metrik tanımı gereği [0,1]) |
| 🟢 OK | aralik | baseline_llm0: ort 0.72 ∈ [0.0, 1.0] (metrik tanımı gereği [0,1]) |
| 🟢 OK | ikincil_aralik | baseline_setfit/s0 val_acc_sst2=0.806 ∈ [0.572,0.95] |
| 🟢 OK | ikincil_aralik | baseline_llm0/s0 val_acc_sst2=0.78 ∈ [0.572,0.95] |
| 🟢 OK | ikincil_aralik | baseline_setfit/s0 val_acc_cr=0.8937 ∈ [0.691,0.93] |
| 🔴 İHLAL | ikincil_aralik | baseline_llm0/s0 val_acc_cr=0.98 ∉ [0.691,0.93] |
| 🟢 OK | ikincil_aralik | baseline_setfit/s0 val_acc_trec=0.768 ∈ [0.282,0.974] |
| 🟢 OK | ikincil_aralik | baseline_llm0/s0 val_acc_trec=0.57 ∈ [0.282,0.974] |
| 🟢 OK | ikincil_aralik | baseline_setfit/s0 val_acc_agnews=0.86 ∈ [0.3,0.938] |
| 🟢 OK | ikincil_aralik | baseline_llm0/s0 val_acc_agnews=0.55 ∈ [0.3,0.938] |
| 🟢 OK | ikincil_aralik | baseline_setfit/s0 setfit_val_acc_cr=0.8937 ∈ [0.847,0.93] |
| 🟢 OK | ikincil_aralik | baseline_setfit/s0 setfit_val_acc_agnews=0.86 ∈ [0.772,0.879] |
| 🟢 OK | ikincil_aralik | baseline_setfit/s0 val_cogunluk_orani_sst2=0.64 ∈ [0.0,0.9] |
| 🟢 OK | ikincil_aralik | baseline_llm0/s0 val_cogunluk_orani_sst2=0.7 ∈ [0.0,0.9] |
| 🟢 OK | ikincil_aralik | baseline_setfit/s0 val_cogunluk_orani_cr=0.608 ∈ [0.0,0.9] |
| 🔴 İHLAL | ikincil_aralik | baseline_llm0/s0 val_cogunluk_orani_cr=0.98 ∉ [0.0,0.9] |
| 🟢 OK | ikincil_aralik | baseline_setfit/s0 val_cogunluk_orani_trec=0.22 ∈ [0.0,0.9] |
| 🟢 OK | ikincil_aralik | baseline_llm0/s0 val_cogunluk_orani_trec=0.42 ∈ [0.0,0.9] |
| 🟢 OK | ikincil_aralik | baseline_setfit/s0 val_cogunluk_orani_agnews=0.276 ∈ [0.0,0.9] |
| 🟢 OK | ikincil_aralik | baseline_llm0/s0 val_cogunluk_orani_agnews=0.62 ∈ [0.0,0.9] |
| 🟢 OK | ikincil_aralik | baseline_llm0/s0 determinizm_ayni_tahmin=1 ∈ [1.0,1.0] |

## Yapılacak
1. Koşum kuyruğu durdu; sıradaki aşama başlatılmadı.
2. Her İHLAL için hata hipotezi kur (beklenti-ihlali.md): kurulum/veri yolu/seed/metrik hesabı.
3. Düzeltme sonra duman aşamasından yeniden; aynı kuyruk adı tekrar koşulmaz (`<ad>-v2`).
4. Beklenti yanlışsa: kaynağıyla düzelt (eşiği sonucu geçirmek için gevşetme yasak).
