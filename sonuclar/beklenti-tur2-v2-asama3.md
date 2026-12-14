# Beklenti Kapısı — kuyruk `tur2-v2` aşama 3 → **GEÇTİ**
*2026-10-19 02:42* · metrik `val_acc_ort` (max) · beklenti: `tur2-v2.beklenti.json` · 4 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| H05_prompt_v2 | 1 | 0.7469 | 0.7469 | 9562.6 |
| H05_prompt_v3 | 1 | 0.7613 | 0.7613 | 2533.3 |
| H05_prompt_v4 | 1 | 0.7109 | 0.7109 | 3553.5 |
| H05_prompt_v5 | 1 | 0.8351 | 0.8351 | 2802.6 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | min_kosum | 4 başarılı koşum (en az 4) |
| 🟢 OK | kollar_farkli | kollar birbirinden farklı |
| 🟢 OK | aralik | H05_prompt_v2: ort 0.7469 ∈ [0.354, 0.894] (şans ortalaması / H05.md İNCELE (1)) |
| 🟢 OK | aralik | H05_prompt_v3: ort 0.7613 ∈ [0.354, 0.894] (şans ortalaması / H05.md İNCELE (1)) |
| 🟢 OK | aralik | H05_prompt_v4: ort 0.7109 ∈ [0.354, 0.894] (şans ortalaması / H05.md İNCELE (1)) |
| 🟢 OK | aralik | H05_prompt_v5: ort 0.8351 ∈ [0.354, 0.894] (şans ortalaması / H05.md İNCELE (1)) |
| 🟢 OK | ikincil_aralik | H05_prompt_v2/s0 kal_val_acc_ort=0.8116 ∈ [0.354,0.894] |
| 🟢 OK | ikincil_aralik | H05_prompt_v3/s0 kal_val_acc_ort=0.8048 ∈ [0.354,0.894] |
| 🟢 OK | ikincil_aralik | H05_prompt_v4/s0 kal_val_acc_ort=0.7775 ∈ [0.354,0.894] |
| 🟢 OK | ikincil_aralik | H05_prompt_v5/s0 kal_val_acc_ort=0.8328 ∈ [0.354,0.894] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2/s0 val_acc_sst2=0.91 ∈ [0.5,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v3/s0 val_acc_sst2=0.88 ∈ [0.5,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v4/s0 val_acc_sst2=0.75 ∈ [0.5,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v5/s0 val_acc_sst2=0.896 ∈ [0.5,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2/s0 val_acc_cr=0.8738 ∈ [0.5,0.924] |
| 🟢 OK | ikincil_aralik | H05_prompt_v3/s0 val_acc_cr=0.897 ∈ [0.5,0.924] |
| 🟢 OK | ikincil_aralik | H05_prompt_v4/s0 val_acc_cr=0.7176 ∈ [0.5,0.924] |
| 🟢 OK | ikincil_aralik | H05_prompt_v5/s0 val_acc_cr=0.8804 ∈ [0.5,0.924] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2/s0 val_acc_trec=0.738 ∈ [0.1667,0.974] |
| 🟢 OK | ikincil_aralik | H05_prompt_v3/s0 val_acc_trec=0.476 ∈ [0.1667,0.974] |
| 🟢 OK | ikincil_aralik | H05_prompt_v4/s0 val_acc_trec=0.506 ∈ [0.1667,0.974] |
| 🟢 OK | ikincil_aralik | H05_prompt_v5/s0 val_acc_trec=0.686 ∈ [0.1667,0.974] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2/s0 val_acc_agnews=0.466 ∈ [0.25,0.938] |
| 🟢 OK | ikincil_aralik | H05_prompt_v3/s0 val_acc_agnews=0.792 ∈ [0.25,0.938] |
| 🟢 OK | ikincil_aralik | H05_prompt_v4/s0 val_acc_agnews=0.87 ∈ [0.25,0.938] |
| 🟢 OK | ikincil_aralik | H05_prompt_v5/s0 val_acc_agnews=0.878 ∈ [0.25,0.938] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2/s0 kal_val_acc_sst2=0.91 ∈ [0.5,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v3/s0 kal_val_acc_sst2=0.912 ∈ [0.5,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v4/s0 kal_val_acc_sst2=0.86 ∈ [0.5,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v5/s0 kal_val_acc_sst2=0.908 ∈ [0.5,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2/s0 kal_val_acc_cr=0.8206 ∈ [0.5,0.924] |
| 🟢 OK | ikincil_aralik | H05_prompt_v3/s0 kal_val_acc_cr=0.8671 ∈ [0.5,0.924] |
| 🟢 OK | ikincil_aralik | H05_prompt_v4/s0 kal_val_acc_cr=0.7741 ∈ [0.5,0.924] |
| 🟢 OK | ikincil_aralik | H05_prompt_v5/s0 kal_val_acc_cr=0.8771 ∈ [0.5,0.924] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2/s0 kal_val_acc_trec=0.708 ∈ [0.1667,0.974] |
| 🟢 OK | ikincil_aralik | H05_prompt_v3/s0 kal_val_acc_trec=0.6 ∈ [0.1667,0.974] |
| 🟢 OK | ikincil_aralik | H05_prompt_v4/s0 kal_val_acc_trec=0.612 ∈ [0.1667,0.974] |
| 🟢 OK | ikincil_aralik | H05_prompt_v5/s0 kal_val_acc_trec=0.646 ∈ [0.1667,0.974] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2/s0 kal_val_acc_agnews=0.808 ∈ [0.25,0.938] |
| 🟢 OK | ikincil_aralik | H05_prompt_v3/s0 kal_val_acc_agnews=0.84 ∈ [0.25,0.938] |
| 🟢 OK | ikincil_aralik | H05_prompt_v4/s0 kal_val_acc_agnews=0.864 ∈ [0.25,0.938] |
| 🟢 OK | ikincil_aralik | H05_prompt_v5/s0 kal_val_acc_agnews=0.9 ∈ [0.25,0.938] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2/s0 val_cogunluk_orani_sst2=0.552 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v3/s0 val_cogunluk_orani_sst2=0.598 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v4/s0 val_cogunluk_orani_sst2=0.728 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v5/s0 val_cogunluk_orani_sst2=0.558 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2/s0 val_cogunluk_orani_cr=0.5681 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v3/s0 val_cogunluk_orani_cr=0.5914 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v4/s0 val_cogunluk_orani_cr=0.6412 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v5/s0 val_cogunluk_orani_cr=0.5548 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2/s0 val_cogunluk_orani_trec=0.254 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v3/s0 val_cogunluk_orani_trec=0.364 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v4/s0 val_cogunluk_orani_trec=0.504 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v5/s0 val_cogunluk_orani_trec=0.268 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2/s0 val_cogunluk_orani_agnews=0.678 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v3/s0 val_cogunluk_orani_agnews=0.354 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v4/s0 val_cogunluk_orani_agnews=0.286 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v5/s0 val_cogunluk_orani_agnews=0.316 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2/s0 g2_acik=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H05_prompt_v3/s0 g2_acik=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H05_prompt_v4/s0 g2_acik=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H05_prompt_v5/s0 g2_acik=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2/s0 determinizm_max_fark=0 ∈ [0.0,0.0001] |
| 🟢 OK | ikincil_aralik | H05_prompt_v3/s0 determinizm_max_fark=0 ∈ [0.0,0.0001] |
| 🟢 OK | ikincil_aralik | H05_prompt_v4/s0 determinizm_max_fark=0 ∈ [0.0,0.0001] |
| 🟢 OK | ikincil_aralik | H05_prompt_v5/s0 determinizm_max_fark=0 ∈ [0.0,0.0001] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2/s0 prompt_sha_dogrulandi=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | H05_prompt_v3/s0 prompt_sha_dogrulandi=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | H05_prompt_v4/s0 prompt_sha_dogrulandi=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | H05_prompt_v5/s0 prompt_sha_dogrulandi=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2/s0 n_val_cr=301 ∈ [301,301] |
| 🟢 OK | ikincil_aralik | H05_prompt_v3/s0 n_val_cr=301 ∈ [301,301] |
| 🟢 OK | ikincil_aralik | H05_prompt_v4/s0 n_val_cr=301 ∈ [301,301] |
| 🟢 OK | ikincil_aralik | H05_prompt_v5/s0 n_val_cr=301 ∈ [301,301] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2/s0 n_val_agnews=500 ∈ [500,500] |
| 🟢 OK | ikincil_aralik | H05_prompt_v3/s0 n_val_agnews=500 ∈ [500,500] |
| 🟢 OK | ikincil_aralik | H05_prompt_v4/s0 n_val_agnews=500 ∈ [500,500] |
| 🟢 OK | ikincil_aralik | H05_prompt_v5/s0 n_val_agnews=500 ∈ [500,500] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2/s0 kal_onsel_n_sst2=100 ∈ [100,100] |
| 🟢 OK | ikincil_aralik | H05_prompt_v3/s0 kal_onsel_n_sst2=100 ∈ [100,100] |
| 🟢 OK | ikincil_aralik | H05_prompt_v4/s0 kal_onsel_n_sst2=100 ∈ [100,100] |
| 🟢 OK | ikincil_aralik | H05_prompt_v5/s0 kal_onsel_n_sst2=100 ∈ [100,100] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2/s0 kal_onsel_n_agnews=100 ∈ [100,100] |
| 🟢 OK | ikincil_aralik | H05_prompt_v3/s0 kal_onsel_n_agnews=100 ∈ [100,100] |
| 🟢 OK | ikincil_aralik | H05_prompt_v4/s0 kal_onsel_n_agnews=100 ∈ [100,100] |
| 🟢 OK | ikincil_aralik | H05_prompt_v5/s0 kal_onsel_n_agnews=100 ∈ [100,100] |
