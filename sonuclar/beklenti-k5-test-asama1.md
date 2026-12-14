# Beklenti Kapısı — kuyruk `k5-test` aşama 1 → **GEÇTİ**
*2026-10-19 03:42* · metrik `val_acc_ort` (max) · beklenti: `k5-test.beklenti.json` · 5 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| baseline_setfit-test | 1 | 0.806 | 0.806 | 235.8 |
| H03_sifir_etiket_pl8-test | 1 | 0.896 | 0.896 | 156.4 |
| baseline_llm0-test | 1 | 0.6562 | 0.6562 | 153.2 |
| H01_llm_kalib_u400-test | 1 | 0.792 | 0.792 | 0.4 |
| H05_prompt_v2-test | 1 | 0.8125 | 0.8125 | 160.4 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | aralik | baseline_setfit-test: ort 0.806 ∈ [0.0, 1.0] (metrik tanımı) |
| 🟢 OK | aralik | H03_sifir_etiket_pl8-test: ort 0.896 ∈ [0.0, 1.0] (metrik tanımı) |
| 🟢 OK | aralik | baseline_llm0-test: ort 0.6562 ∈ [0.0, 1.0] (metrik tanımı) |
| 🟢 OK | aralik | H01_llm_kalib_u400-test: ort 0.792 ∈ [0.0, 1.0] (metrik tanımı) |
| 🟢 OK | aralik | H05_prompt_v2-test: ort 0.8125 ∈ [0.0, 1.0] (metrik tanımı) |
| 🟢 OK | min_kosum | 5 başarılı koşum (en az 5) |
| 🟢 OK | ikincil_aralik | baseline_setfit-test/s0 denetim_etiketli_testjsonl_erisim_tahmin_sonu=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H03_sifir_etiket_pl8-test/s0 denetim_etiketli_testjsonl_erisim_tahmin_sonu=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | baseline_llm0-test/s0 denetim_etiketli_testjsonl_erisim_tahmin_sonu=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H01_llm_kalib_u400-test/s0 denetim_etiketli_testjsonl_erisim_tahmin_sonu=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2-test/s0 denetim_etiketli_testjsonl_erisim_tahmin_sonu=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | baseline_setfit-test/s0 sf_valrep_uyum_min=1 ∈ [0.99,1.0] |
| 🟢 OK | ikincil_aralik | H03_sifir_etiket_pl8-test/s0 h03_valrep_uyum_min=1 ∈ [0.99,1.0] |
| 🟢 OK | ikincil_aralik | baseline_llm0-test/s0 llm1_valrep_uyum_min=1 ∈ [1.0,1.0] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2-test/s0 p2_valrep_uyum_min=1 ∈ [1.0,1.0] |
| 🟢 OK | ikincil_aralik | H01_llm_kalib_u400-test/s0 h01_valrep_uyum_min=1 ∈ [1.0,1.0] |
| 🟢 OK | ikincil_aralik | baseline_llm0-test/s0 llm1_valrep_maxdlogp=7.248e-05 ∈ [0.0,0.001] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2-test/s0 p2_valrep_maxdlogp=5.054e-05 ∈ [0.0,0.001] |
| 🟢 OK | ikincil_aralik | baseline_setfit-test/s0 ckpt_yeniden_yukleme_maxdp=0 ∈ [0.0,1e-06] |
| 🟢 OK | ikincil_aralik | H03_sifir_etiket_pl8-test/s0 ckpt_yeniden_yukleme_maxdp=0 ∈ [0.0,1e-06] |
| 🟢 OK | ikincil_aralik | baseline_setfit-test/s0 k5_kanca_maxfark=2.682e-07 ∈ [0.0,1e-05] |
| 🟢 OK | ikincil_aralik | H03_sifir_etiket_pl8-test/s0 k5_kanca_maxfark=2.384e-07 ∈ [0.0,1e-05] |
| 🟢 OK | ikincil_aralik | H03_sifir_etiket_pl8-test/s0 denetim_gold_dosya_erisim=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | baseline_setfit-test/s0 testmetin_proba_sonlu_sst2=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | H03_sifir_etiket_pl8-test/s0 testmetin_proba_sonlu_sst2=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | baseline_llm0-test/s0 testmetin_logp_sonlu_sst2=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | H01_llm_kalib_u400-test/s0 testmetin_logp_sonlu_sst2=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2-test/s0 testmetin_logp_sonlu_sst2=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | baseline_llm0-test/s0 testmetin_logp_sonlu_cr=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | H01_llm_kalib_u400-test/s0 testmetin_logp_sonlu_cr=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2-test/s0 testmetin_logp_sonlu_cr=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | baseline_llm0-test/s0 testmetin_logp_sonlu_trec=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | H01_llm_kalib_u400-test/s0 testmetin_logp_sonlu_trec=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2-test/s0 testmetin_logp_sonlu_trec=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | baseline_llm0-test/s0 testmetin_logp_sonlu_agnews=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | H01_llm_kalib_u400-test/s0 testmetin_logp_sonlu_agnews=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2-test/s0 testmetin_logp_sonlu_agnews=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | baseline_setfit-test/s0 denetim_etiketli_testjsonl_erisim=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H03_sifir_etiket_pl8-test/s0 denetim_etiketli_testjsonl_erisim=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | baseline_llm0-test/s0 denetim_etiketli_testjsonl_erisim=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H01_llm_kalib_u400-test/s0 denetim_etiketli_testjsonl_erisim=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2-test/s0 denetim_etiketli_testjsonl_erisim=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | baseline_setfit-test/s0 k5_etiket_okundu=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H03_sifir_etiket_pl8-test/s0 k5_etiket_okundu=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | baseline_llm0-test/s0 k5_etiket_okundu=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H01_llm_kalib_u400-test/s0 k5_etiket_okundu=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2-test/s0 k5_etiket_okundu=0 ∈ [0,0] |
