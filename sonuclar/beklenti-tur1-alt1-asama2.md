# Beklenti Kapısı — kuyruk `tur1-alt1` aşama 2 → **GEÇTİ**
*2026-10-18 07:37* · metrik `val_acc_ort` (max) · beklenti: `tur1-alt1.beklenti.json` · 1 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| alt1_onbellek | 1 | 0.6975 | 0.6975 | 1712.2 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | min_kosum | 1 başarılı koşum (en az 1) |
| 🟢 OK | aralik | alt1_onbellek: ort 0.6975 ∈ [0.6925, 0.7025] (ebeveyn baseline_llm0'ın AYNI 100'lük tabakalı alt kümelerdeki val_acc_ort'u 0.6975 ± (1 − 0.995) (argmax uyum eşiği, H01.md öldürme (iii))) |
| 🟢 OK | ikincil_aralik | alt1_onbellek/s0 val_argmax_ebeveyn_uyum_min=1 ∈ [0.995,1.0] |
| 🟢 OK | ikincil_aralik | alt1_onbellek/s0 determinizm_ayni_tahmin=1 ∈ [1.0,1.0] |
| 🟢 OK | ikincil_aralik | alt1_onbellek/s0 val_etiket_kutlesi_sst2=1 ∈ [0.98998,1.0] |
| 🟢 OK | ikincil_aralik | alt1_onbellek/s0 val_etiket_kutlesi_cr=1 ∈ [0.98997,1.0] |
| 🟢 OK | ikincil_aralik | alt1_onbellek/s0 val_etiket_kutlesi_agnews=0.9943 ∈ [0.98482,1.0] |
| 🟢 OK | ikincil_aralik | alt1_onbellek/s0 n_u_sst2=100 ∈ [100,100] |
| 🟢 OK | ikincil_aralik | alt1_onbellek/s0 n_u_agnews=100 ∈ [100,100] |
