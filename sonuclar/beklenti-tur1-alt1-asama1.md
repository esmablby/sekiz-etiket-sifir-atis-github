# Beklenti Kapısı — kuyruk `tur1-alt1` aşama 1 → **GEÇTİ**
*2026-10-18 07:09* · metrik `val_acc_ort` (max) · beklenti: `tur1-alt1.beklenti.json` · 1 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| alt1_onbellek | 1 | 0.7 | 0.7 | 397.7 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | aralik | alt1_onbellek: ort 0.7 ∈ [0.0, 1.0] (metrik tanımı gereği [0,1]) |
| 🟢 OK | min_kosum | 1 başarılı koşum (en az 1) |
| 🟢 OK | ikincil_aralik | alt1_onbellek/s0 val_argmax_ebeveyn_uyum_min=1 ∈ [0.995,1.0] |
| 🟢 OK | ikincil_aralik | alt1_onbellek/s0 determinizm_ayni_tahmin=1 ∈ [1.0,1.0] |
| 🟢 OK | ikincil_aralik | alt1_onbellek/s0 val_etiket_kutlesi_sst2=1 ∈ [0.98998,1.0] |
| 🟢 OK | ikincil_aralik | alt1_onbellek/s0 val_etiket_kutlesi_cr=1 ∈ [0.98997,1.0] |
| 🟢 OK | ikincil_aralik | alt1_onbellek/s0 val_etiket_kutlesi_agnews=0.9902 ∈ [0.98482,1.0] |
