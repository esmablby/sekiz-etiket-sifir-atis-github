# Leaderboard — metrik `val_acc_agnews` (yüksek iyi), baseline `baseline_setfit`

| # | varyant | n seed | ort ± std | min / max | Δ vs baseline | p (eşleştirilmiş) | durum |
|---|---|---|---|---|---|---|---|
| 1 | H05_prompt_v5 | 1 | 0.878 ± 0 | 0.878 / 0.878 | +0.0312 | p=— (n=1) | YETERSİZ SEED (<3) |
| 2 | H02_hibrit_pl8 | 5 | 0.8748 ± 0.0143 | 0.856 / 0.892 | +0.028 | p=0.127 (n=5) | OK |
| 3 | H05_prompt_v4 | 1 | 0.87 ± 0 | 0.87 / 0.87 | +0.0232 | p=— (n=1) | YETERSİZ SEED (<3) |
| 4 | H03_sifir_etiket_pl8 | 5 | 0.8688 ± 0.00502 | 0.86 / 0.872 | +0.022 | p=0.247 (n=5) | OK |
| 5 | H01_llm_kalib_u400 | 5 | 0.8548 ± 0.00502 | 0.85 / 0.862 | +0.008 | p=0.602 (n=5) | OK |
| 6 | H04_router_q10 | 5 | 0.8536 ± 0.0243 | 0.826 / 0.888 | +0.0068 | p=0.352 (n=5) | OK |
| 7 | baseline_setfit | 5 | 0.8468 ± 0.0332 | 0.802 / 0.878 | +0 | p=— (n=5) | BASELINE |
| 8 | H05_prompt_v3 | 1 | 0.792 ± 0 | 0.792 / 0.792 | -0.0548 | p=— (n=1) | YETERSİZ SEED (<3) |
| 9 | baseline_llm0 | 1 | 0.572 ± 0 | 0.572 / 0.572 | -0.2748 | p=— (n=1) | YETERSİZ SEED (<3) |
| 10 | alt1_onbellek | 1 | 0.572 ± 0 | 0.572 / 0.572 | -0.2748 | p=— (n=1) | YETERSİZ SEED (<3) |
| 11 | H05_prompt_v2 | 1 | 0.466 ± 0 | 0.466 / 0.466 | -0.3808 | p=— (n=1) | YETERSİZ SEED (<3) |

_Yalnız damgalı (rc=0, metrics var) koşumlar sayıldı. n<3 varyant makaleye giremez._
