# Leaderboard — metrik `val_acc_sst2` (yüksek iyi), baseline `baseline_setfit`

| # | varyant | n seed | ort ± std | min / max | Δ vs baseline | p (eşleştirilmiş) | durum |
|---|---|---|---|---|---|---|---|
| 1 | H05_prompt_v2 | 1 | 0.91 ± 0 | 0.91 / 0.91 | +0.036 | p=— (n=1) | YETERSİZ SEED (<3) |
| 2 | H05_prompt_v5 | 1 | 0.896 ± 0 | 0.896 / 0.896 | +0.022 | p=— (n=1) | YETERSİZ SEED (<3) |
| 3 | H04_router_q10 | 5 | 0.8832 ± 0.033 | 0.83 / 0.91 | +0.0092 | p=0.156 (n=5) | OK |
| 4 | H05_prompt_v3 | 1 | 0.88 ± 0 | 0.88 / 0.88 | +0.006 | p=— (n=1) | YETERSİZ SEED (<3) |
| 5 | H02_hibrit_pl8 | 5 | 0.876 ± 0.00707 | 0.864 / 0.882 | +0.002 | p=0.914 (n=5) | OK |
| 6 | baseline_setfit | 5 | 0.874 ± 0.0399 | 0.806 / 0.908 | +0 | p=— (n=5) | BASELINE |
| 7 | H03_sifir_etiket_pl8 | 5 | 0.8736 ± 0.0167 | 0.85 / 0.896 | -0.0004 | p=0.988 (n=5) | OK |
| 8 | H01_llm_kalib_u400 | 5 | 0.86 ± 0.00141 | 0.858 / 0.862 | -0.014 | p=0.479 (n=5) | OK |
| 9 | baseline_llm0 | 1 | 0.778 ± 0 | 0.778 / 0.778 | -0.096 | p=— (n=1) | YETERSİZ SEED (<3) |
| 10 | alt1_onbellek | 1 | 0.778 ± 0 | 0.778 / 0.778 | -0.096 | p=— (n=1) | YETERSİZ SEED (<3) |
| 11 | H05_prompt_v4 | 1 | 0.75 ± 0 | 0.75 / 0.75 | -0.124 | p=— (n=1) | YETERSİZ SEED (<3) |

_Yalnız damgalı (rc=0, metrics var) koşumlar sayıldı. n<3 varyant makaleye giremez._
