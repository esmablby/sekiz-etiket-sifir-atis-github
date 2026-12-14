# Beklenti Kapısı — kuyruk `tur2-h04-v2` aşama 2 → **GEÇTİ**
*2026-10-18 20:03* · metrik `val_acc_ort` (max) · beklenti: `tur2-h04-v2.beklenti.json` · 1 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| H04_router_q10 | 1 | 0.8306 | 0.8306 | 0.3 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | min_kosum | 1 başarılı koşum (en az 1) |
| 🟢 OK | aralik | H04_router_q10: ort 0.8306 ∈ [0.731922, 0.861922] (alt: SF_0 0.831922 − 0.10 (H04.md sağlık bandı: q=0.10'da router SF_k'den en fazla devir oranı kadar sapabilir); üst: SF_0 + 0.03 (H04.md İNCELE (1) ort Δ > +3.0 puan)) |
| 🟢 OK | ikincil_aralik | H04_router_q10/s0 h04_delta_ort=-0.001314 ∈ [-0.1,0.03] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s0 h04_delta_sst2=0.024 ∈ [-0.1,0.08] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s0 h04_delta_cr=-0.02326 ∈ [-0.1,0.08] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s0 h04_delta_trec=0.004 ∈ [-0.1,0.08] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s0 h04_delta_agnews=-0.01 ∈ [-0.1,0.08] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s0 val_acc_sst2=0.83 ∈ [0.55,0.95] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s0 val_acc_cr=0.8704 ∈ [0.55,0.924] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s0 val_acc_trec=0.772 ∈ [0.2167,0.974] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s0 val_acc_agnews=0.85 ∈ [0.3,0.938] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s0 router_devir_orani_sst2=0.1 ∈ [0.098,0.102] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s0 router_devir_orani_cr=0.09967 ∈ [0.0967,0.1033] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s0 router_devir_orani_trec=0.1 ∈ [0.098,0.102] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s0 router_devir_orani_agnews=0.1 ∈ [0.098,0.102] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s0 router_degisen_tahmin_n_agnews=21 ∈ [1,50] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s0 denetim_iii_gecti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s0 denetim_oracle_ihlal=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s0 denetim_saglik_bandi_ihlal=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s0 denetim_gold_dosya_erisim=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s0 denetim_test_dosya_erisim=0 ∈ [0,0] |
