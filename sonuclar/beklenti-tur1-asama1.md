# Beklenti Kapısı — kuyruk `tur1` aşama 1 → **GEÇTİ**
*2026-10-18 12:49* · metrik `val_acc_ort` (max) · beklenti: `tur1.beklenti.json` · 3 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| H01_llm_kalib_u400 | 1 | 0.8 | 0.8 | 0.4 |
| H02_hibrit_pl8 | 1 | 0.9 | 0.9 | 395.3 |
| H03_sifir_etiket_pl8 | 1 | 0.8 | 0.8 | 147.2 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | aralik | H01_llm_kalib_u400: ort 0.8 ∈ [0.0, 1.0] (metrik tanımı gereği [0,1]) |
| 🟢 OK | aralik | H02_hibrit_pl8: ort 0.9 ∈ [0.0, 1.0] (metrik tanımı gereği [0,1]) |
| 🟢 OK | aralik | H03_sifir_etiket_pl8: ort 0.8 ∈ [0.0, 1.0] (metrik tanımı gereği [0,1]) |
| 🟢 OK | min_kosum | 3 başarılı koşum (en az 3) |
| 🟢 OK | ikincil_aralik | H01_llm_kalib_u400/s0 denetim_gold_dosya_erisim=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H02_hibrit_pl8/s0 denetim_gold_dosya_erisim=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H03_sifir_etiket_pl8/s0 denetim_gold_dosya_erisim=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H01_llm_kalib_u400/s0 denetim_test_dosya_erisim=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H02_hibrit_pl8/s0 denetim_test_dosya_erisim=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H03_sifir_etiket_pl8/s0 denetim_test_dosya_erisim=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H02_hibrit_pl8/s0 n_pseudo_sst2=16 ∈ [16,16] |
| 🟢 OK | ikincil_aralik | H03_sifir_etiket_pl8/s0 n_pseudo_sst2=16 ∈ [16,16] |
| 🟢 OK | ikincil_aralik | H02_hibrit_pl8/s0 h02_n_gold_egitim=16 ∈ [16,16] |
| 🟢 OK | ikincil_aralik | H03_sifir_etiket_pl8/s0 h03_n_gold_egitim=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H01_llm_kalib_u400/s0 kalib_onsel_n_sst2=400 ∈ [400,400] |
| 🟢 OK | ikincil_aralik | H01_llm_kalib_u400/s0 denetim_onbellek_ebeveyn_uyum_agnews=1 ∈ [0.995,1.0] |
