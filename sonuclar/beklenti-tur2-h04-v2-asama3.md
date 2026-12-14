# Beklenti Kapısı — kuyruk `tur2-h04-v2` aşama 3 → **GEÇTİ**
*2026-10-18 20:03* · metrik `val_acc_ort` (max) · beklenti: `tur2-h04-v2.beklenti.json` · 5 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| H04_router_q10 | 5 | 0.8464 | 0.8306, 0.8406, 0.8694, 0.8313, 0.8603 | 0.3 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | min_kosum | 5 başarılı koşum (en az 5) |
| 🟢 OK | farkli_seedler_farkli | H04_router_q10: seed'ler farklı |
| 🟢 OK | aralik | H04_router_q10: ort 0.8464 ∈ [0.7436, 0.8736] (alt: SF 5-seed ort 0.8436 − 0.10 (sağlık bandı); üst: H04.md İNCELE (1) ort Δ > +3.0 puan. Öldürme (i)/(ii) tahlilcide) |
| 🟢 OK | ikincil_aralik | H04_router_q10/s0 h04_delta_sst2=0.024 ∈ [-0.1,0.08] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s1 h04_delta_sst2=0 ∈ [-0.1,0.08] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s2 h04_delta_sst2=0.02 ∈ [-0.1,0.08] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s3 h04_delta_sst2=0 ∈ [-0.1,0.08] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s4 h04_delta_sst2=0.002 ∈ [-0.1,0.08] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s0 h04_delta_cr=-0.02326 ∈ [-0.1,0.08] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s1 h04_delta_cr=0.003322 ∈ [-0.1,0.08] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s2 h04_delta_cr=0 ∈ [-0.1,0.08] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s3 h04_delta_cr=-0.009967 ∈ [-0.1,0.08] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s4 h04_delta_cr=-0.006645 ∈ [-0.1,0.08] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s0 h04_delta_trec=0.004 ∈ [-0.1,0.08] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s1 h04_delta_trec=0.016 ∈ [-0.1,0.08] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s2 h04_delta_trec=0.01 ∈ [-0.1,0.08] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s3 h04_delta_trec=-0.012 ∈ [-0.1,0.08] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s4 h04_delta_trec=-0.004 ∈ [-0.1,0.08] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s0 h04_delta_agnews=-0.01 ∈ [-0.1,0.08] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s1 h04_delta_agnews=0.024 ∈ [-0.1,0.08] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s2 h04_delta_agnews=0.01 ∈ [-0.1,0.08] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s3 h04_delta_agnews=0.016 ∈ [-0.1,0.08] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s4 h04_delta_agnews=-0.006 ∈ [-0.1,0.08] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s0 val_acc_sst2=0.83 ∈ [0.55,0.95] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s1 val_acc_sst2=0.894 ∈ [0.55,0.95] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s2 val_acc_sst2=0.908 ∈ [0.55,0.95] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s3 val_acc_sst2=0.874 ∈ [0.55,0.95] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s4 val_acc_sst2=0.91 ∈ [0.55,0.95] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s0 val_acc_cr=0.8704 ∈ [0.55,0.924] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s1 val_acc_cr=0.8804 ∈ [0.55,0.924] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s2 val_acc_cr=0.8937 ∈ [0.55,0.924] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s3 val_acc_cr=0.8671 ∈ [0.55,0.924] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s4 val_acc_cr=0.887 ∈ [0.55,0.924] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s0 val_acc_trec=0.772 ∈ [0.2167,0.974] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s1 val_acc_trec=0.762 ∈ [0.2167,0.974] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s2 val_acc_trec=0.788 ∈ [0.2167,0.974] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s3 val_acc_trec=0.746 ∈ [0.2167,0.974] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s4 val_acc_trec=0.778 ∈ [0.2167,0.974] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s0 val_acc_agnews=0.85 ∈ [0.3,0.938] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s1 val_acc_agnews=0.826 ∈ [0.3,0.938] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s2 val_acc_agnews=0.888 ∈ [0.3,0.938] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s3 val_acc_agnews=0.838 ∈ [0.3,0.938] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s4 val_acc_agnews=0.866 ∈ [0.3,0.938] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s0 denetim_iii_gecti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s1 denetim_iii_gecti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s2 denetim_iii_gecti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s3 denetim_iii_gecti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s4 denetim_iii_gecti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s0 denetim_oracle_ihlal=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s1 denetim_oracle_ihlal=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s2 denetim_oracle_ihlal=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s3 denetim_oracle_ihlal=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s4 denetim_oracle_ihlal=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s0 denetim_saglik_bandi_ihlal=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s1 denetim_saglik_bandi_ihlal=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s2 denetim_saglik_bandi_ihlal=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s3 denetim_saglik_bandi_ihlal=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s4 denetim_saglik_bandi_ihlal=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s0 denetim_devir_orani_sapma_max=0.0003322 ∈ [0,0.0034] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s1 denetim_devir_orani_sapma_max=0.0003322 ∈ [0,0.0034] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s2 denetim_devir_orani_sapma_max=0.0003322 ∈ [0,0.0034] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s3 denetim_devir_orani_sapma_max=0.0003322 ∈ [0,0.0034] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s4 denetim_devir_orani_sapma_max=0.0003322 ∈ [0,0.0034] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s0 denetim_gold_dosya_erisim=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s1 denetim_gold_dosya_erisim=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s2 denetim_gold_dosya_erisim=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s3 denetim_gold_dosya_erisim=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s4 denetim_gold_dosya_erisim=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s0 denetim_test_dosya_erisim=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s1 denetim_test_dosya_erisim=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s2 denetim_test_dosya_erisim=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s3 denetim_test_dosya_erisim=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H04_router_q10/s4 denetim_test_dosya_erisim=0 ∈ [0,0] |
