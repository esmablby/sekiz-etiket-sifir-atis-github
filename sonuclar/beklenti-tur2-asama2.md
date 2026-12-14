# Beklenti Kapısı — kuyruk `tur2` aşama 2 → **İHLAL — BÜYÜK KOŞUMA GEÇİLMEZ**
*2026-10-18 21:33* · metrik `val_acc_ort` (max) · beklenti: `tur2.beklenti.json` · 4 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| H05_prompt_v2 | 1 | 0.77 | 0.77 | 1398.9 |
| H05_prompt_v3 | 1 | 0.795 | 0.795 | 373.7 |
| H05_prompt_v4 | 1 | 0.695 | 0.695 | 528.7 |
| H05_prompt_v5 | 1 | 0.835 | 0.835 | 403.2 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | min_kosum | 4 başarılı koşum (en az 4) |
| 🟢 OK | kollar_farkli | kollar birbirinden farklı |
| 🟢 OK | aralik | H05_prompt_v2: ort 0.77 ∈ [0.354, 0.894] (alt: setlerin şans düzeyi ortalaması (0.5, 0.5, 1/6, 0.25 → 0.354; şans altı = puanlama/etiket kayması arızası); üst: H05.md İNCELE (1) val_acc_ort > 0.894 (SF + 5 puan)) |
| 🟢 OK | aralik | H05_prompt_v3: ort 0.795 ∈ [0.354, 0.894] (alt: setlerin şans düzeyi ortalaması (0.5, 0.5, 1/6, 0.25 → 0.354; şans altı = puanlama/etiket kayması arızası); üst: H05.md İNCELE (1) val_acc_ort > 0.894 (SF + 5 puan)) |
| 🟢 OK | aralik | H05_prompt_v4: ort 0.695 ∈ [0.354, 0.894] (alt: setlerin şans düzeyi ortalaması (0.5, 0.5, 1/6, 0.25 → 0.354; şans altı = puanlama/etiket kayması arızası); üst: H05.md İNCELE (1) val_acc_ort > 0.894 (SF + 5 puan)) |
| 🟢 OK | aralik | H05_prompt_v5: ort 0.835 ∈ [0.354, 0.894] (alt: setlerin şans düzeyi ortalaması (0.5, 0.5, 1/6, 0.25 → 0.354; şans altı = puanlama/etiket kayması arızası); üst: H05.md İNCELE (1) val_acc_ort > 0.894 (SF + 5 puan)) |
| 🟢 OK | ikincil_aralik | H05_prompt_v2/s0 kal_val_acc_ort=0.82 ∈ [0.354,0.894] |
| 🟢 OK | ikincil_aralik | H05_prompt_v3/s0 kal_val_acc_ort=0.805 ∈ [0.354,0.894] |
| 🟢 OK | ikincil_aralik | H05_prompt_v4/s0 kal_val_acc_ort=0.775 ∈ [0.354,0.894] |
| 🟢 OK | ikincil_aralik | H05_prompt_v5/s0 kal_val_acc_ort=0.83 ∈ [0.354,0.894] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2/s0 val_acc_sst2=0.9 ∈ [0.5,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v3/s0 val_acc_sst2=0.9 ∈ [0.5,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v4/s0 val_acc_sst2=0.78 ∈ [0.5,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v5/s0 val_acc_sst2=0.92 ∈ [0.5,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2/s0 val_acc_cr=0.88 ∈ [0.5,0.924] |
| 🟢 OK | ikincil_aralik | H05_prompt_v3/s0 val_acc_cr=0.88 ∈ [0.5,0.924] |
| 🟢 OK | ikincil_aralik | H05_prompt_v4/s0 val_acc_cr=0.62 ∈ [0.5,0.924] |
| 🟢 OK | ikincil_aralik | H05_prompt_v5/s0 val_acc_cr=0.84 ∈ [0.5,0.924] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2/s0 val_acc_trec=0.8 ∈ [0.1667,0.974] |
| 🟢 OK | ikincil_aralik | H05_prompt_v3/s0 val_acc_trec=0.56 ∈ [0.1667,0.974] |
| 🟢 OK | ikincil_aralik | H05_prompt_v4/s0 val_acc_trec=0.48 ∈ [0.1667,0.974] |
| 🟢 OK | ikincil_aralik | H05_prompt_v5/s0 val_acc_trec=0.66 ∈ [0.1667,0.974] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2/s0 val_acc_agnews=0.5 ∈ [0.25,0.938] |
| 🟢 OK | ikincil_aralik | H05_prompt_v3/s0 val_acc_agnews=0.84 ∈ [0.25,0.938] |
| 🟢 OK | ikincil_aralik | H05_prompt_v4/s0 val_acc_agnews=0.9 ∈ [0.25,0.938] |
| 🟢 OK | ikincil_aralik | H05_prompt_v5/s0 val_acc_agnews=0.92 ∈ [0.25,0.938] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2/s0 kal_val_acc_sst2=0.9 ∈ [0.5,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v3/s0 kal_val_acc_sst2=0.9 ∈ [0.5,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v4/s0 kal_val_acc_sst2=0.9 ∈ [0.5,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v5/s0 kal_val_acc_sst2=0.92 ∈ [0.5,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2/s0 kal_val_acc_cr=0.84 ∈ [0.5,0.924] |
| 🟢 OK | ikincil_aralik | H05_prompt_v3/s0 kal_val_acc_cr=0.84 ∈ [0.5,0.924] |
| 🟢 OK | ikincil_aralik | H05_prompt_v4/s0 kal_val_acc_cr=0.68 ∈ [0.5,0.924] |
| 🟢 OK | ikincil_aralik | H05_prompt_v5/s0 kal_val_acc_cr=0.84 ∈ [0.5,0.924] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2/s0 kal_val_acc_trec=0.72 ∈ [0.1667,0.974] |
| 🟢 OK | ikincil_aralik | H05_prompt_v3/s0 kal_val_acc_trec=0.62 ∈ [0.1667,0.974] |
| 🟢 OK | ikincil_aralik | H05_prompt_v4/s0 kal_val_acc_trec=0.6 ∈ [0.1667,0.974] |
| 🟢 OK | ikincil_aralik | H05_prompt_v5/s0 kal_val_acc_trec=0.62 ∈ [0.1667,0.974] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2/s0 kal_val_acc_agnews=0.82 ∈ [0.25,0.938] |
| 🟢 OK | ikincil_aralik | H05_prompt_v3/s0 kal_val_acc_agnews=0.86 ∈ [0.25,0.938] |
| 🟢 OK | ikincil_aralik | H05_prompt_v4/s0 kal_val_acc_agnews=0.92 ∈ [0.25,0.938] |
| 🔴 İHLAL | ikincil_aralik | H05_prompt_v5/s0 kal_val_acc_agnews=0.94 ∉ [0.25,0.938] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2/s0 val_cogunluk_orani_sst2=0.54 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v3/s0 val_cogunluk_orani_sst2=0.58 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v4/s0 val_cogunluk_orani_sst2=0.7 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v5/s0 val_cogunluk_orani_sst2=0.52 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2/s0 val_cogunluk_orani_cr=0.6 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v3/s0 val_cogunluk_orani_cr=0.6 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v4/s0 val_cogunluk_orani_cr=0.74 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v5/s0 val_cogunluk_orani_cr=0.56 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2/s0 val_cogunluk_orani_trec=0.24 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v3/s0 val_cogunluk_orani_trec=0.4 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v4/s0 val_cogunluk_orani_trec=0.56 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v5/s0 val_cogunluk_orani_trec=0.32 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v2/s0 val_cogunluk_orani_agnews=0.72 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v3/s0 val_cogunluk_orani_agnews=0.36 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v4/s0 val_cogunluk_orani_agnews=0.26 ∈ [0.0,0.95] |
| 🟢 OK | ikincil_aralik | H05_prompt_v5/s0 val_cogunluk_orani_agnews=0.3 ∈ [0.0,0.95] |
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
| 🟢 OK | ikincil_aralik | H05_prompt_v2/s0 kal_onsel_n_agnews=20 ∈ [20,20] |
| 🟢 OK | ikincil_aralik | H05_prompt_v3/s0 kal_onsel_n_agnews=20 ∈ [20,20] |
| 🟢 OK | ikincil_aralik | H05_prompt_v4/s0 kal_onsel_n_agnews=20 ∈ [20,20] |
| 🟢 OK | ikincil_aralik | H05_prompt_v5/s0 kal_onsel_n_agnews=20 ∈ [20,20] |

## Yapılacak
1. Koşum kuyruğu durdu; sıradaki aşama başlatılmadı.
2. Her İHLAL için hata hipotezi kur (beklenti-ihlali.md): kurulum/veri yolu/seed/metrik hesabı.
3. Düzeltme sonra duman aşamasından yeniden; aynı kuyruk adı tekrar koşulmaz (`<ad>-v2`).
4. Beklenti yanlışsa: kaynağıyla düzelt (eşiği sonucu geçirmek için gevşetme yasak).
