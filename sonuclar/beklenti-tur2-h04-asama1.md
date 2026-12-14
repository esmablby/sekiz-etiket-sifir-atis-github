# Beklenti Kapısı — kuyruk `tur2-h04` aşama 1 → **İHLAL — BÜYÜK KOŞUMA GEÇİLMEZ**
*2026-10-18 20:03* · metrik `val_acc_ort` (max) · beklenti: `tur2-h04.beklenti.json` · 5 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| H04_router_q10 | 1 | 0.83 | 0.83 | 0.3 |
| H04_denetim_q0 | 1 | 0.8319 | 0.8319 | 0.3 |
| H04_denetim_q1 | 1 | 0.792 | 0.792 | 0.4 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🔴 İHLAL | mekanik | 2 koşum rc≠0: 20261018-200239_H04_denetim_q0_s0(rc=96), 20261018-200239_H04_denetim_q1_s0(rc=96) |
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | aralik | H04_router_q10: ort 0.83 ∈ [0.0, 1.0] (metrik tanımı gereği [0,1]) |
| 🟢 OK | aralik | H04_denetim_q0: ort 0.8319 ∈ [0.0, 1.0] (metrik tanımı gereği [0,1]) |
| 🟢 OK | aralik | H04_denetim_q1: ort 0.792 ∈ [0.0, 1.0] (metrik tanımı gereği [0,1]) |
| 🟢 OK | min_kosum | 3 başarılı koşum (en az 3) |
| 🟢 OK | ikincil_aralik | H04_router_q10/s0 denetim_iii_gecti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | H04_denetim_q0/s0 denetim_iii_gecti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | H04_denetim_q1/s0 denetim_iii_gecti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s0 denetim_q0_sf_fark=0 ∈ [0,1e-09] |
| 🟢 OK | ikincil_aralik | H04_denetim_q0/s0 denetim_q0_sf_fark=0 ∈ [0,1e-09] |
| 🟢 OK | ikincil_aralik | H04_denetim_q1/s0 denetim_q0_sf_fark=0 ∈ [0,1e-09] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s0 denetim_q1_h01_fark=0 ∈ [0,1e-09] |
| 🟢 OK | ikincil_aralik | H04_denetim_q0/s0 denetim_q1_h01_fark=0 ∈ [0,1e-09] |
| 🟢 OK | ikincil_aralik | H04_denetim_q1/s0 denetim_q1_h01_fark=0 ∈ [0,1e-09] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s0 denetim_devir_orani_sapma_max=0 ∈ [0,0.0034] |
| 🟢 OK | ikincil_aralik | H04_denetim_q0/s0 denetim_devir_orani_sapma_max=0 ∈ [0,0.0034] |
| 🟢 OK | ikincil_aralik | H04_denetim_q1/s0 denetim_devir_orani_sapma_max=0 ∈ [0,0.0034] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s0 denetim_gold_dosya_erisim=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H04_denetim_q0/s0 denetim_gold_dosya_erisim=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H04_denetim_q1/s0 denetim_gold_dosya_erisim=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s0 denetim_test_dosya_erisim=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H04_denetim_q0/s0 denetim_test_dosya_erisim=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H04_denetim_q1/s0 denetim_test_dosya_erisim=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s0 denetim_oracle_ihlal=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H04_denetim_q0/s0 denetim_oracle_ihlal=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H04_denetim_q1/s0 denetim_oracle_ihlal=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s0 denetim_saglik_bandi_ihlal=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H04_denetim_q0/s0 denetim_saglik_bandi_ihlal=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H04_denetim_q1/s0 denetim_saglik_bandi_ihlal=0 ∈ [0,0] |

## Yapılacak
1. Koşum kuyruğu durdu; sıradaki aşama başlatılmadı.
2. Her İHLAL için hata hipotezi kur (beklenti-ihlali.md): kurulum/veri yolu/seed/metrik hesabı.
3. Düzeltme sonra duman aşamasından yeniden; aynı kuyruk adı tekrar koşulmaz (`<ad>-v2`).
4. Beklenti yanlışsa: kaynağıyla düzelt (eşiği sonucu geçirmek için gevşetme yasak).
