# Beklenti Kapısı — kuyruk `tur2` aşama 1 → **GEÇTİ**
*2026-10-18 20:48* · metrik `val_acc_ort` (max) · beklenti: `tur2.beklenti.json` · 5 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| H05_prompt_v1_tekrar | 1 | 0.7 | 0.7 | 300.0 |
| H05_prompt_v2 | 1 | 0.8 | 0.8 | 683.0 |
| H05_prompt_v3 | 1 | 0.8125 | 0.8125 | 205.3 |
| H05_prompt_v4 | 1 | 0.675 | 0.675 | 283.2 |
| H05_prompt_v5 | 1 | 0.8375 | 0.8375 | 221.7 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | aralik | H05_prompt_v1_tekrar: ort 0.7 ∈ [0.0, 1.0] (metrik tanımı gereği [0,1]) |
| 🟢 OK | aralik | H05_prompt_v2: ort 0.8 ∈ [0.0, 1.0] (metrik tanımı gereği [0,1]) |
| 🟢 OK | aralik | H05_prompt_v3: ort 0.8125 ∈ [0.0, 1.0] (metrik tanımı gereği [0,1]) |
| 🟢 OK | aralik | H05_prompt_v4: ort 0.675 ∈ [0.0, 1.0] (metrik tanımı gereği [0,1]) |
| 🟢 OK | aralik | H05_prompt_v5: ort 0.8375 ∈ [0.0, 1.0] (metrik tanımı gereği [0,1]) |
| 🟢 OK | min_kosum | 5 başarılı koşum (en az 5) |
| 🟢 OK | ikincil_aralik | H05_prompt_v1_tekrar/s0 g1_argmax_uyum_min=1 ∈ [1.0,1.0] |
| 🟢 OK | ikincil_aralik | H05_prompt_v1_tekrar/s0 g1_max_dlogp=7.248e-05 ∈ [0.0,0.0001] |
| 🟢 OK | ikincil_aralik | H05_prompt_v1_tekrar/s0 determinizm_max_fark=0 ∈ [0.0,0.0001] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2/s0 determinizm_max_fark=0 ∈ [0.0,0.0001] |
| 🟢 OK | ikincil_aralik | H05_prompt_v3/s0 determinizm_max_fark=0 ∈ [0.0,0.0001] |
| 🟢 OK | ikincil_aralik | H05_prompt_v4/s0 determinizm_max_fark=0 ∈ [0.0,0.0001] |
| 🟢 OK | ikincil_aralik | H05_prompt_v5/s0 determinizm_max_fark=0 ∈ [0.0,0.0001] |
| 🟢 OK | ikincil_aralik | H05_prompt_v1_tekrar/s0 determinizm_ayni_tahmin=1 ∈ [1.0,1.0] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2/s0 determinizm_ayni_tahmin=1 ∈ [1.0,1.0] |
| 🟢 OK | ikincil_aralik | H05_prompt_v3/s0 determinizm_ayni_tahmin=1 ∈ [1.0,1.0] |
| 🟢 OK | ikincil_aralik | H05_prompt_v4/s0 determinizm_ayni_tahmin=1 ∈ [1.0,1.0] |
| 🟢 OK | ikincil_aralik | H05_prompt_v5/s0 determinizm_ayni_tahmin=1 ∈ [1.0,1.0] |
| 🟢 OK | ikincil_aralik | H05_prompt_v1_tekrar/s0 g2_acik=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2/s0 g2_acik=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H05_prompt_v3/s0 g2_acik=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H05_prompt_v4/s0 g2_acik=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H05_prompt_v5/s0 g2_acik=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H05_prompt_v1_tekrar/s0 prompt_sha_dogrulandi=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2/s0 prompt_sha_dogrulandi=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | H05_prompt_v3/s0 prompt_sha_dogrulandi=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | H05_prompt_v4/s0 prompt_sha_dogrulandi=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | H05_prompt_v5/s0 prompt_sha_dogrulandi=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | H05_prompt_v1_tekrar/s0 val_cogunluk_orani_sst2=0.7 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2/s0 val_cogunluk_orani_sst2=0.55 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v3/s0 val_cogunluk_orani_sst2=0.55 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v4/s0 val_cogunluk_orani_sst2=0.7 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v5/s0 val_cogunluk_orani_sst2=0.5 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v1_tekrar/s0 val_cogunluk_orani_cr=0.55 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2/s0 val_cogunluk_orani_cr=0.65 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v3/s0 val_cogunluk_orani_cr=0.65 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v4/s0 val_cogunluk_orani_cr=0.75 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v5/s0 val_cogunluk_orani_cr=0.6 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v1_tekrar/s0 val_cogunluk_orani_trec=0.4 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2/s0 val_cogunluk_orani_trec=0.3 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v3/s0 val_cogunluk_orani_trec=0.4 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v4/s0 val_cogunluk_orani_trec=0.5 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v5/s0 val_cogunluk_orani_trec=0.4 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v1_tekrar/s0 val_cogunluk_orani_agnews=0.6 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2/s0 val_cogunluk_orani_agnews=0.75 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v3/s0 val_cogunluk_orani_agnews=0.35 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v4/s0 val_cogunluk_orani_agnews=0.3 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v5/s0 val_cogunluk_orani_agnews=0.35 ∈ [0.0,0.95] |
