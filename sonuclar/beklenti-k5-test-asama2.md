# Beklenti Kapısı — kuyruk `k5-test` aşama 2 → **İHLAL — BÜYÜK KOŞUMA GEÇİLMEZ**
*2026-10-19 04:47* · metrik `val_acc_ort` (max) · beklenti: `k5-test.beklenti.json` · 11 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| baseline_setfit-test | 2 | 0.8212 | 0.8308, 0.8115 | 548.9 |
| H03_sifir_etiket_pl8-test | 2 | 0.7519 | 0.7585, 0.7452 | 484.8 |
| baseline_llm0-test | 1 | 0.695 | 0.695 | 539.0 |
| H01_llm_kalib_u400-test | 2 | 0.7913 | 0.792, 0.7906 | 0.4 |
| H05_prompt_v3-test | 1 | 0.8333 | 0.8333 | 196.2 |
| H05_prompt_v5-test | 1 | 0.875 | 0.875 | 200.3 |
| H05_prompt_v4-test | 1 | 0.6875 | 0.6875 | 259.8 |
| H05_prompt_v2-test | 1 | 0.7917 | 0.7917 | 665.1 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | farkli_seedler_farkli | baseline_setfit-test: seed'ler farklı |
| 🟢 OK | farkli_seedler_farkli | H03_sifir_etiket_pl8-test: seed'ler farklı |
| 🟢 OK | farkli_seedler_farkli | H01_llm_kalib_u400-test: seed'ler farklı |
| 🟢 OK | aralik | baseline_setfit-test: ort 0.8212 ∈ [0.0, 1.0] (metrik tanımı) |
| 🟢 OK | aralik | H03_sifir_etiket_pl8-test: ort 0.7519 ∈ [0.0, 1.0] (metrik tanımı) |
| 🟢 OK | aralik | baseline_llm0-test: ort 0.695 ∈ [0.0, 1.0] (metrik tanımı) |
| 🟢 OK | aralik | H01_llm_kalib_u400-test: ort 0.7913 ∈ [0.0, 1.0] (metrik tanımı) |
| 🟢 OK | aralik | H05_prompt_v3-test: ort 0.8333 ∈ [0.0, 1.0] (metrik tanımı) |
| 🟢 OK | aralik | H05_prompt_v5-test: ort 0.875 ∈ [0.0, 1.0] (metrik tanımı) |
| 🟢 OK | aralik | H05_prompt_v4-test: ort 0.6875 ∈ [0.0, 1.0] (metrik tanımı) |
| 🟢 OK | aralik | H05_prompt_v2-test: ort 0.7917 ∈ [0.0, 1.0] (metrik tanımı) |
| 🟢 OK | min_kosum | 11 başarılı koşum (en az 11) |
| 🟢 OK | ikincil_aralik | baseline_setfit-test/s0 denetim_etiketli_testjsonl_erisim_tahmin_sonu=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | baseline_setfit-test/s1 denetim_etiketli_testjsonl_erisim_tahmin_sonu=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H03_sifir_etiket_pl8-test/s0 denetim_etiketli_testjsonl_erisim_tahmin_sonu=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H03_sifir_etiket_pl8-test/s1 denetim_etiketli_testjsonl_erisim_tahmin_sonu=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | baseline_llm0-test/s0 denetim_etiketli_testjsonl_erisim_tahmin_sonu=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H01_llm_kalib_u400-test/s0 denetim_etiketli_testjsonl_erisim_tahmin_sonu=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H01_llm_kalib_u400-test/s1 denetim_etiketli_testjsonl_erisim_tahmin_sonu=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H05_prompt_v3-test/s0 denetim_etiketli_testjsonl_erisim_tahmin_sonu=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H05_prompt_v5-test/s0 denetim_etiketli_testjsonl_erisim_tahmin_sonu=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H05_prompt_v4-test/s0 denetim_etiketli_testjsonl_erisim_tahmin_sonu=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2-test/s0 denetim_etiketli_testjsonl_erisim_tahmin_sonu=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | baseline_setfit-test/s0 sf_valrep_uyum_min=1 ∈ [0.99,1.0] |
| 🟢 OK | ikincil_aralik | baseline_setfit-test/s1 sf_valrep_uyum_min=1 ∈ [0.99,1.0] |
| 🟢 OK | ikincil_aralik | H03_sifir_etiket_pl8-test/s0 h03_valrep_uyum_min=1 ∈ [0.99,1.0] |
| 🟢 OK | ikincil_aralik | H03_sifir_etiket_pl8-test/s1 h03_valrep_uyum_min=1 ∈ [0.99,1.0] |
| 🟢 OK | ikincil_aralik | baseline_llm0-test/s0 llm1_valrep_uyum_min=1 ∈ [1.0,1.0] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2-test/s0 p2_valrep_uyum_min=1 ∈ [1.0,1.0] |
| 🟢 OK | ikincil_aralik | H05_prompt_v3-test/s0 p3_valrep_uyum_min=1 ∈ [1.0,1.0] |
| 🟢 OK | ikincil_aralik | H05_prompt_v4-test/s0 p4_valrep_uyum_min=1 ∈ [1.0,1.0] |
| 🟢 OK | ikincil_aralik | H05_prompt_v5-test/s0 p5_valrep_uyum_min=1 ∈ [1.0,1.0] |
| 🟢 OK | ikincil_aralik | H01_llm_kalib_u400-test/s0 h01_valrep_uyum_min=1 ∈ [1.0,1.0] |
| 🟢 OK | ikincil_aralik | H01_llm_kalib_u400-test/s1 h01_valrep_uyum_min=1 ∈ [1.0,1.0] |
| 🟢 OK | ikincil_aralik | baseline_llm0-test/s0 llm1_valrep_maxdlogp=0.000139 ∈ [0.0,0.001] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2-test/s0 p2_valrep_maxdlogp=5.054e-05 ∈ [0.0,0.001] |
| 🟢 OK | ikincil_aralik | H05_prompt_v3-test/s0 p3_valrep_maxdlogp=7.439e-05 ∈ [0.0,0.001] |
| 🟢 OK | ikincil_aralik | H05_prompt_v4-test/s0 p4_valrep_maxdlogp=4.959e-05 ∈ [0.0,0.001] |
| 🟢 OK | ikincil_aralik | H05_prompt_v5-test/s0 p5_valrep_maxdlogp=6.771e-05 ∈ [0.0,0.001] |
| 🟢 OK | ikincil_aralik | baseline_setfit-test/s0 ckpt_yeniden_yukleme_maxdp=4.172e-07 ∈ [0.0,1e-06] |
| 🔴 İHLAL | ikincil_aralik | baseline_setfit-test/s1 ckpt_yeniden_yukleme_maxdp=1.431e-06 ∉ [0.0,1e-06] |
| 🔴 İHLAL | ikincil_aralik | H03_sifir_etiket_pl8-test/s0 ckpt_yeniden_yukleme_maxdp=1.192e-06 ∉ [0.0,1e-06] |
| 🟢 OK | ikincil_aralik | H03_sifir_etiket_pl8-test/s1 ckpt_yeniden_yukleme_maxdp=3.576e-07 ∈ [0.0,1e-06] |
| 🟢 OK | ikincil_aralik | baseline_setfit-test/s0 k5_kanca_maxfark=1.669e-06 ∈ [0.0,1e-05] |
| 🟢 OK | ikincil_aralik | baseline_setfit-test/s1 k5_kanca_maxfark=1.49e-06 ∈ [0.0,1e-05] |
| 🟢 OK | ikincil_aralik | H03_sifir_etiket_pl8-test/s0 k5_kanca_maxfark=4.768e-07 ∈ [0.0,1e-05] |
| 🟢 OK | ikincil_aralik | H03_sifir_etiket_pl8-test/s1 k5_kanca_maxfark=1.401e-06 ∈ [0.0,1e-05] |
| 🟢 OK | ikincil_aralik | H03_sifir_etiket_pl8-test/s0 denetim_gold_dosya_erisim=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H03_sifir_etiket_pl8-test/s1 denetim_gold_dosya_erisim=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | baseline_setfit-test/s0 testmetin_proba_sonlu_cr=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | baseline_setfit-test/s1 testmetin_proba_sonlu_cr=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | H03_sifir_etiket_pl8-test/s0 testmetin_proba_sonlu_cr=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | H03_sifir_etiket_pl8-test/s1 testmetin_proba_sonlu_cr=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | baseline_setfit-test/s0 testmetin_proba_sonlu_trec=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | baseline_setfit-test/s1 testmetin_proba_sonlu_trec=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | H03_sifir_etiket_pl8-test/s0 testmetin_proba_sonlu_trec=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | H03_sifir_etiket_pl8-test/s1 testmetin_proba_sonlu_trec=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | baseline_llm0-test/s0 testmetin_logp_sonlu_sst2=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | H01_llm_kalib_u400-test/s0 testmetin_logp_sonlu_sst2=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | H01_llm_kalib_u400-test/s1 testmetin_logp_sonlu_sst2=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | H05_prompt_v3-test/s0 testmetin_logp_sonlu_sst2=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | H05_prompt_v5-test/s0 testmetin_logp_sonlu_sst2=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | H05_prompt_v4-test/s0 testmetin_logp_sonlu_sst2=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2-test/s0 testmetin_logp_sonlu_sst2=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | baseline_llm0-test/s0 testmetin_logp_sonlu_cr=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | H01_llm_kalib_u400-test/s0 testmetin_logp_sonlu_cr=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | H01_llm_kalib_u400-test/s1 testmetin_logp_sonlu_cr=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | H05_prompt_v3-test/s0 testmetin_logp_sonlu_cr=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | H05_prompt_v5-test/s0 testmetin_logp_sonlu_cr=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | H05_prompt_v4-test/s0 testmetin_logp_sonlu_cr=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2-test/s0 testmetin_logp_sonlu_cr=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | baseline_llm0-test/s0 testmetin_logp_sonlu_trec=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | H01_llm_kalib_u400-test/s0 testmetin_logp_sonlu_trec=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | H01_llm_kalib_u400-test/s1 testmetin_logp_sonlu_trec=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | H05_prompt_v3-test/s0 testmetin_logp_sonlu_trec=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | H05_prompt_v5-test/s0 testmetin_logp_sonlu_trec=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | H05_prompt_v4-test/s0 testmetin_logp_sonlu_trec=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2-test/s0 testmetin_logp_sonlu_trec=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | baseline_llm0-test/s0 testmetin_logp_sonlu_agnews=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | H01_llm_kalib_u400-test/s0 testmetin_logp_sonlu_agnews=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | H01_llm_kalib_u400-test/s1 testmetin_logp_sonlu_agnews=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | H05_prompt_v3-test/s0 testmetin_logp_sonlu_agnews=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | H05_prompt_v5-test/s0 testmetin_logp_sonlu_agnews=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | H05_prompt_v4-test/s0 testmetin_logp_sonlu_agnews=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2-test/s0 testmetin_logp_sonlu_agnews=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | baseline_setfit-test/s0 denetim_etiketli_testjsonl_erisim=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | baseline_setfit-test/s1 denetim_etiketli_testjsonl_erisim=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H03_sifir_etiket_pl8-test/s0 denetim_etiketli_testjsonl_erisim=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H03_sifir_etiket_pl8-test/s1 denetim_etiketli_testjsonl_erisim=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | baseline_llm0-test/s0 denetim_etiketli_testjsonl_erisim=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H01_llm_kalib_u400-test/s0 denetim_etiketli_testjsonl_erisim=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H01_llm_kalib_u400-test/s1 denetim_etiketli_testjsonl_erisim=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H05_prompt_v3-test/s0 denetim_etiketli_testjsonl_erisim=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H05_prompt_v5-test/s0 denetim_etiketli_testjsonl_erisim=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H05_prompt_v4-test/s0 denetim_etiketli_testjsonl_erisim=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2-test/s0 denetim_etiketli_testjsonl_erisim=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | baseline_setfit-test/s0 k5_etiket_okundu=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | baseline_setfit-test/s1 k5_etiket_okundu=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H03_sifir_etiket_pl8-test/s0 k5_etiket_okundu=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H03_sifir_etiket_pl8-test/s1 k5_etiket_okundu=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | baseline_llm0-test/s0 k5_etiket_okundu=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H01_llm_kalib_u400-test/s0 k5_etiket_okundu=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H01_llm_kalib_u400-test/s1 k5_etiket_okundu=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H05_prompt_v3-test/s0 k5_etiket_okundu=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H05_prompt_v5-test/s0 k5_etiket_okundu=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H05_prompt_v4-test/s0 k5_etiket_okundu=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2-test/s0 k5_etiket_okundu=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | baseline_llm0-test/s0 testmetin_cogunluk_orani_sst2=0.68 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H01_llm_kalib_u400-test/s0 testmetin_cogunluk_orani_sst2=0.56 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H01_llm_kalib_u400-test/s1 testmetin_cogunluk_orani_sst2=0.56 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v3-test/s0 testmetin_cogunluk_orani_sst2=0.52 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v5-test/s0 testmetin_cogunluk_orani_sst2=0.56 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v4-test/s0 testmetin_cogunluk_orani_sst2=0.76 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2-test/s0 testmetin_cogunluk_orani_sst2=0.56 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | baseline_setfit-test/s0 testmetin_cogunluk_orani_cr=0.53 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | baseline_setfit-test/s1 testmetin_cogunluk_orani_cr=0.65 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H03_sifir_etiket_pl8-test/s0 testmetin_cogunluk_orani_cr=0.55 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H03_sifir_etiket_pl8-test/s1 testmetin_cogunluk_orani_cr=0.54 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | baseline_llm0-test/s0 testmetin_cogunluk_orani_cr=0.56 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H01_llm_kalib_u400-test/s0 testmetin_cogunluk_orani_cr=0.56 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H01_llm_kalib_u400-test/s1 testmetin_cogunluk_orani_cr=0.52 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v3-test/s0 testmetin_cogunluk_orani_cr=0.56 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v5-test/s0 testmetin_cogunluk_orani_cr=0.56 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v4-test/s0 testmetin_cogunluk_orani_cr=0.6 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2-test/s0 testmetin_cogunluk_orani_cr=0.52 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | baseline_setfit-test/s0 testmetin_cogunluk_orani_trec=0.32 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | baseline_setfit-test/s1 testmetin_cogunluk_orani_trec=0.34 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H03_sifir_etiket_pl8-test/s0 testmetin_cogunluk_orani_trec=0.32 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H03_sifir_etiket_pl8-test/s1 testmetin_cogunluk_orani_trec=0.33 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | baseline_llm0-test/s0 testmetin_cogunluk_orani_trec=0.36 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H01_llm_kalib_u400-test/s0 testmetin_cogunluk_orani_trec=0.28 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H01_llm_kalib_u400-test/s1 testmetin_cogunluk_orani_trec=0.28 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v3-test/s0 testmetin_cogunluk_orani_trec=0.56 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v5-test/s0 testmetin_cogunluk_orani_trec=0.32 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v4-test/s0 testmetin_cogunluk_orani_trec=0.6 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2-test/s0 testmetin_cogunluk_orani_trec=0.48 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | baseline_llm0-test/s0 testmetin_cogunluk_orani_agnews=0.76 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H01_llm_kalib_u400-test/s0 testmetin_cogunluk_orani_agnews=0.36 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H01_llm_kalib_u400-test/s1 testmetin_cogunluk_orani_agnews=0.32 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v3-test/s0 testmetin_cogunluk_orani_agnews=0.4 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v5-test/s0 testmetin_cogunluk_orani_agnews=0.48 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v4-test/s0 testmetin_cogunluk_orani_agnews=0.36 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2-test/s0 testmetin_cogunluk_orani_agnews=0.84 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | baseline_llm0-test/s0 kal_testmetin_cogunluk_orani_sst2=0.56 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v3-test/s0 kal_testmetin_cogunluk_orani_sst2=0.52 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v5-test/s0 kal_testmetin_cogunluk_orani_sst2=0.52 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v4-test/s0 kal_testmetin_cogunluk_orani_sst2=0.52 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2-test/s0 kal_testmetin_cogunluk_orani_sst2=0.56 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | baseline_llm0-test/s0 kal_testmetin_cogunluk_orani_cr=0.56 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v3-test/s0 kal_testmetin_cogunluk_orani_cr=0.56 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v5-test/s0 kal_testmetin_cogunluk_orani_cr=0.56 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v4-test/s0 kal_testmetin_cogunluk_orani_cr=0.56 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2-test/s0 kal_testmetin_cogunluk_orani_cr=0.56 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | baseline_llm0-test/s0 kal_testmetin_cogunluk_orani_trec=0.32 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v3-test/s0 kal_testmetin_cogunluk_orani_trec=0.4 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v5-test/s0 kal_testmetin_cogunluk_orani_trec=0.32 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v4-test/s0 kal_testmetin_cogunluk_orani_trec=0.48 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2-test/s0 kal_testmetin_cogunluk_orani_trec=0.28 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | baseline_llm0-test/s0 kal_testmetin_cogunluk_orani_agnews=0.36 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v3-test/s0 kal_testmetin_cogunluk_orani_agnews=0.36 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v5-test/s0 kal_testmetin_cogunluk_orani_agnews=0.44 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v4-test/s0 kal_testmetin_cogunluk_orani_agnews=0.36 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2-test/s0 kal_testmetin_cogunluk_orani_agnews=0.36 ∈ [0.0,0.95] |

## Yapılacak
1. Koşum kuyruğu durdu; sıradaki aşama başlatılmadı.
2. Her İHLAL için hata hipotezi kur (beklenti-ihlali.md): kurulum/veri yolu/seed/metrik hesabı.
3. Düzeltme sonra duman aşamasından yeniden; aynı kuyruk adı tekrar koşulmaz (`<ad>-v2`).
4. Beklenti yanlışsa: kaynağıyla düzelt (eşiği sonucu geçirmek için gevşetme yasak).
