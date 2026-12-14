# Leaderboard — metrik `val_acc_trec` (yüksek iyi), baseline `baseline_setfit`

| # | varyant | n seed | ort ± std | min / max | Δ vs baseline | p (eşleştirilmiş) | durum |
|---|---|---|---|---|---|---|---|
| 1 | H04_router_q10 | 5 | 0.7692 ± 0.016 | 0.746 / 0.788 | +0.0028 | p=0.603 (n=5) | OK |
| 2 | baseline_setfit | 5 | 0.7664 ± 0.0147 | 0.746 / 0.782 | +0 | p=— (n=5) | BASELINE |
| 3 | H02_hibrit_pl8 | 5 | 0.7568 ± 0.0286 | 0.718 / 0.79 | -0.0096 | p=0.449 (n=5) | OK |
| 4 | H05_prompt_v2 | 1 | 0.738 ± 0 | 0.738 / 0.738 | -0.0284 | p=— (n=1) | YETERSİZ SEED (<3) |
| 5 | H05_prompt_v5 | 1 | 0.686 ± 0 | 0.686 / 0.686 | -0.0804 | p=— (n=1) | YETERSİZ SEED (<3) |
| 6 | baseline_llm0 | 1 | 0.638 ± 0 | 0.638 / 0.638 | -0.1284 | p=— (n=1) | YETERSİZ SEED (<3) |
| 7 | alt1_onbellek | 1 | 0.638 ± 0 | 0.638 / 0.638 | -0.1284 | p=— (n=1) | YETERSİZ SEED (<3) |
| 8 | H01_llm_kalib_u400 | 5 | 0.6288 ± 0.00923 | 0.62 / 0.642 | -0.1376 | p=4.34e-05 (n=5) | OK |
| 9 | H03_sifir_etiket_pl8 | 5 | 0.6196 ± 0.0158 | 0.6 / 0.64 | -0.1468 | p=9.27e-05 (n=5) | OK |
| 10 | H05_prompt_v4 | 1 | 0.506 ± 0 | 0.506 / 0.506 | -0.2604 | p=— (n=1) | YETERSİZ SEED (<3) |
| 11 | H05_prompt_v3 | 1 | 0.476 ± 0 | 0.476 / 0.476 | -0.2904 | p=— (n=1) | YETERSİZ SEED (<3) |

_Yalnız damgalı (rc=0, metrics var) koşumlar sayıldı. n<3 varyant makaleye giremez._
