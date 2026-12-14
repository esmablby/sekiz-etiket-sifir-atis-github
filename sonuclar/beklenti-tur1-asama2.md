# Beklenti Kapısı — kuyruk `tur1` aşama 2 → **GEÇTİ**
*2026-10-18 13:59* · metrik `val_acc_ort` (max) · beklenti: `tur1.beklenti.json` · 4 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| H01_llm_kalib_u400 | 2 | 0.7913 | 0.792, 0.7906 | 0.4 |
| H02_hibrit_pl8 | 1 | 0.8425 | 0.8425 | 2960.6 |
| H03_sifir_etiket_pl8 | 1 | 0.8025 | 0.8025 | 1230.7 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | farkli_seedler_farkli | H01_llm_kalib_u400: seed'ler farklı |
| 🟢 OK | kollar_farkli | kollar birbirinden farklı |
| 🟢 OK | min_kosum | 4 başarılı koşum (en az 4) |
| 🟢 OK | aralik | H01_llm_kalib_u400: ort 0.7913 ∈ [0.0, 1.0] (metrik tanımı gereği [0,1]) |
| 🟢 OK | aralik | H02_hibrit_pl8: ort 0.8425 ∈ [0.0, 1.0] (metrik tanımı gereği [0,1]) |
| 🟢 OK | aralik | H03_sifir_etiket_pl8: ort 0.8025 ∈ [0.0, 1.0] (metrik tanımı gereği [0,1]) |
| 🟢 OK | ikincil_aralik | H01_llm_kalib_u400/s0 h01_val_acc_ort=0.792 ∈ [0.6989,0.84883] |
| 🟢 OK | ikincil_aralik | H01_llm_kalib_u400/s1 h01_val_acc_ort=0.7906 ∈ [0.6989,0.84883] |
| 🟢 OK | ikincil_aralik | H01_llm_kalib_u400/s0 h01_val_acc_sst2=0.86 ∈ [0.55,0.95] |
| 🟢 OK | ikincil_aralik | H01_llm_kalib_u400/s1 h01_val_acc_sst2=0.862 ∈ [0.55,0.95] |
| 🟢 OK | ikincil_aralik | H01_llm_kalib_u400/s0 h01_val_acc_cr=0.814 ∈ [0.55,0.924] |
| 🟢 OK | ikincil_aralik | H01_llm_kalib_u400/s1 h01_val_acc_cr=0.8306 ∈ [0.55,0.924] |
| 🟢 OK | ikincil_aralik | H01_llm_kalib_u400/s0 h01_val_acc_trec=0.642 ∈ [0.2167,0.938] |
| 🟢 OK | ikincil_aralik | H01_llm_kalib_u400/s1 h01_val_acc_trec=0.62 ∈ [0.2167,0.938] |
| 🟢 OK | ikincil_aralik | H01_llm_kalib_u400/s0 h01_val_acc_agnews=0.852 ∈ [0.3,0.872] |
| 🟢 OK | ikincil_aralik | H01_llm_kalib_u400/s1 h01_val_acc_agnews=0.85 ∈ [0.3,0.872] |
| 🟢 OK | ikincil_aralik | H01_llm_kalib_u400/s0 kalib_onsel_n_agnews=400 ∈ [400,400] |
| 🟢 OK | ikincil_aralik | H01_llm_kalib_u400/s1 kalib_onsel_n_agnews=400 ∈ [400,400] |
| 🟢 OK | ikincil_aralik | H01_llm_kalib_u400/s0 denetim_u_kesisim_val_agnews=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H01_llm_kalib_u400/s1 denetim_u_kesisim_val_agnews=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H01_llm_kalib_u400/s0 denetim_onbellek_ebeveyn_uyum_trec=1 ∈ [0.995,1.0] |
| 🟢 OK | ikincil_aralik | H01_llm_kalib_u400/s1 denetim_onbellek_ebeveyn_uyum_trec=1 ∈ [0.995,1.0] |
| 🟢 OK | ikincil_aralik | H02_hibrit_pl8/s0 h02_val_acc_ort=0.8425 ∈ [0.7925,0.8725] |
| 🟢 OK | ikincil_aralik | H02_hibrit_pl8/s0 h02_val_acc_sst2=0.85 ∈ [0.55,0.95] |
| 🟢 OK | ikincil_aralik | H02_hibrit_pl8/s0 h02_val_acc_cr=0.91 ∈ [0.55,0.924] |
| 🟢 OK | ikincil_aralik | H02_hibrit_pl8/s0 h02_val_acc_trec=0.76 ∈ [0.2167,0.974] |
| 🟢 OK | ikincil_aralik | H02_hibrit_pl8/s0 h02_val_acc_agnews=0.85 ∈ [0.3,0.9] |
| 🟢 OK | ikincil_aralik | H02_hibrit_pl8/s0 h02_egitim_sure_orani=1.806 ∈ [1.2,3.0] |
| 🟢 OK | ikincil_aralik | H02_hibrit_pl8/s0 h02_n_gold_egitim=112 ∈ [112,112] |
| 🟢 OK | ikincil_aralik | H03_sifir_etiket_pl8/s0 h03_val_acc_ort=0.8025 ∈ [0.6975,0.8636] |
| 🟢 OK | ikincil_aralik | H03_sifir_etiket_pl8/s0 h03_val_acc_sst2=0.84 ∈ [0.55,0.95] |
| 🟢 OK | ikincil_aralik | H03_sifir_etiket_pl8/s0 h03_val_acc_cr=0.89 ∈ [0.55,0.924] |
| 🟢 OK | ikincil_aralik | H03_sifir_etiket_pl8/s0 h03_val_acc_trec=0.6 ∈ [0.2167,0.91] |
| 🟢 OK | ikincil_aralik | H03_sifir_etiket_pl8/s0 h03_val_acc_agnews=0.88 ∈ [0.3,0.88] |
| 🟢 OK | ikincil_aralik | H03_sifir_etiket_pl8/s0 h03_egitim_sure_orani=0.724 ∈ [0.5,1.5] |
| 🟢 OK | ikincil_aralik | H03_sifir_etiket_pl8/s0 h03_n_gold_egitim=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H02_hibrit_pl8/s0 n_pseudo_sst2=16 ∈ [16,16] |
| 🟢 OK | ikincil_aralik | H03_sifir_etiket_pl8/s0 n_pseudo_sst2=16 ∈ [16,16] |
| 🟢 OK | ikincil_aralik | H02_hibrit_pl8/s0 n_pseudo_cr=16 ∈ [16,16] |
| 🟢 OK | ikincil_aralik | H03_sifir_etiket_pl8/s0 n_pseudo_cr=16 ∈ [16,16] |
| 🟢 OK | ikincil_aralik | H02_hibrit_pl8/s0 n_pseudo_agnews=32 ∈ [32,32] |
| 🟢 OK | ikincil_aralik | H03_sifir_etiket_pl8/s0 n_pseudo_agnews=32 ∈ [32,32] |
| 🟢 OK | ikincil_aralik | H02_hibrit_pl8/s0 n_pseudo_trec=48 ∈ [24,48] |
| 🟢 OK | ikincil_aralik | H03_sifir_etiket_pl8/s0 n_pseudo_trec=48 ∈ [24,48] |
| 🟢 OK | ikincil_aralik | H02_hibrit_pl8/s0 pseudo_dogruluk_sst2=1 ∈ [0.6,1.0] |
| 🟢 OK | ikincil_aralik | H03_sifir_etiket_pl8/s0 pseudo_dogruluk_sst2=1 ∈ [0.6,1.0] |
| 🟢 OK | ikincil_aralik | H02_hibrit_pl8/s0 pseudo_dogruluk_cr=1 ∈ [0.6,1.0] |
| 🟢 OK | ikincil_aralik | H03_sifir_etiket_pl8/s0 pseudo_dogruluk_cr=1 ∈ [0.6,1.0] |
| 🟢 OK | ikincil_aralik | H02_hibrit_pl8/s0 pseudo_dogruluk_trec=0.875 ∈ [0.6,1.0] |
| 🟢 OK | ikincil_aralik | H03_sifir_etiket_pl8/s0 pseudo_dogruluk_trec=0.875 ∈ [0.6,1.0] |
| 🟢 OK | ikincil_aralik | H02_hibrit_pl8/s0 pseudo_dogruluk_agnews=0.9375 ∈ [0.6,1.0] |
| 🟢 OK | ikincil_aralik | H03_sifir_etiket_pl8/s0 pseudo_dogruluk_agnews=0.9375 ∈ [0.6,1.0] |
| 🟢 OK | ikincil_aralik | H01_llm_kalib_u400/s0 denetim_gold_dosya_erisim=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H01_llm_kalib_u400/s1 denetim_gold_dosya_erisim=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H02_hibrit_pl8/s0 denetim_gold_dosya_erisim=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H03_sifir_etiket_pl8/s0 denetim_gold_dosya_erisim=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H01_llm_kalib_u400/s0 denetim_test_dosya_erisim=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H01_llm_kalib_u400/s1 denetim_test_dosya_erisim=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H02_hibrit_pl8/s0 denetim_test_dosya_erisim=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H03_sifir_etiket_pl8/s0 denetim_test_dosya_erisim=0 ∈ [0,0] |
