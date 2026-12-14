# Leaderboard — metrik `val_acc_ort` (yüksek iyi), baseline `baseline_setfit`

| # | varyant | n seed | ort ± std | min / max | Δ vs baseline | p (eşleştirilmiş) | durum |
|---|---|---|---|---|---|---|---|
| 1 | H02_hibrit_pl8 | 5 | 0.8468 ± 0.00667 | 0.8366 / 0.8541 | +0.003273 | p=0.614 (n=5) | OK |
| 2 | H04_router_q10 | 5 | 0.8464 ± 0.0176 | 0.8306 / 0.8694 | +0.002873 | p=0.408 (n=5) | OK |
| 3 | baseline_setfit | 5 | 0.8436 ± 0.0166 | 0.8298 / 0.8639 | +0 | p=— (n=5) | BASELINE |
| 4 | H05_prompt_v5 | 1 | 0.8351 ± 0 | 0.8351 / 0.8351 | -0.008461 | p=— (n=1) | YETERSİZ SEED (<3) |
| 5 | H03_sifir_etiket_pl8 | 5 | 0.8098 ± 0.0121 | 0.7918 / 0.8208 | -0.03379 | p=0.0388 (n=5) | OK |
| 6 | H01_llm_kalib_u400 | 5 | 0.792 ± 0.00321 | 0.7876 / 0.7961 | -0.05151 | p=0.00264 (n=5) | OK |
| 7 | H05_prompt_v3 | 1 | 0.7613 ± 0 | 0.7613 / 0.7613 | -0.08231 | p=— (n=1) | YETERSİZ SEED (<3) |
| 8 | H05_prompt_v2 | 1 | 0.7469 ± 0 | 0.7469 / 0.7469 | -0.09662 | p=— (n=1) | YETERSİZ SEED (<3) |
| 9 | H05_prompt_v4 | 1 | 0.7109 ± 0 | 0.7109 / 0.7109 | -0.1327 | p=— (n=1) | YETERSİZ SEED (<3) |
| 10 | baseline_llm0 | 1 | 0.6988 ± 0 | 0.6988 / 0.6988 | -0.1447 | p=— (n=1) | YETERSİZ SEED (<3) |
| 11 | alt1_onbellek | 1 | 0.6988 ± 0 | 0.6988 / 0.6988 | -0.1447 | p=— (n=1) | YETERSİZ SEED (<3) |

_Yalnız damgalı (rc=0, metrics var) koşumlar sayıldı. n<3 varyant makaleye giremez._
