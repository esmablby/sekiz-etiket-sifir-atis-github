# H04 — `H04_router_q10` (güven-kaskadı router, etiketsiz q=0.10)

**Ebeveynden farkı (tek cümle):** `baseline_setfit` run_k'nin tahminleri aynen alınır; yalnız SF maks-olasılığı en düşük
⌊0.10·N_d⌋ val örneğinin tahmini H01_k'nin kalibre LLM tahminiyle (`argmax logp_kalibre`) değiştirilir.

- Girdi (salt-okunur): `runs/<baseline_setfit aşama-3 run_k>/preds_<set>.jsonl` (`skorlar`) ve
  `runs/<H01_llm_kalib_u400 run_k>/preds_<set>.jsonl` (`logp_kalibre`, `logp`), A5 için `onbellek/llm0` U2000. Model çağrısı yok (< 1 s).
- Devir kümesi yalnız SF skorlarından; eşitlik val sırası artan. Gold yalnız metrik bloğunda (+ A4 referansı) okunur.
- Denetim (iii): aynı `yonlendir()` ile q=0 → SF_k, q=1 → H01_k `val_acc_ort` |fark|<1e-9 (`denetim_q0_sf_fark`,
  `denetim_q1_h01_fark`, `denetim_iii_gecti`); metin/val_index sırası assert. Ayrıca `--q 0` / `--q 1` ile ayrı koşum
  (`H04_denetim_q0/q1`, aşama 1). Başarısızlıkta rc=4.
- Ablasyon anahtarları: A1 `abl_ham_q10_*`, A2 `abl_egri_{kal,ham}_q<005..100>_*`, A3 `abl_yuzdelik_*`,
  A4 `abl_etiketli_dev_*` (leaderboard DIŞI; q seçimi yarım A'da, devir kümesi tam-val etiketsiz eşikle), A5 `abl_u2000_q10_*`,
  A6 `oracle_*`, `router_oracle_bosluk_yakalama*`. Yanlış-seçim: `router_devir_<set>_{sf1_l1,sf1_l0_zararli,sf0_l1_yararli,sf0_l0}`.
- Özet: `h04_rapor.py` → `sonuclar/h04-router.md`.

```powershell
& $PY varyantlar\H04_router\router.py --seed 0 --q 0.10 --out <RUN_DIR> [--setler sst2] [--llm-kaynak kalibre|ham|u2000]
& $PY varyantlar\H04_router\h04_rapor.py --kuyruk tur2-h04-v2
```
Koşumlar `kosum.py --kuyruk tur2-h04-v2` ile foreground (her biri < 1 s); kapı `kuyruk/tur2-h04-v2.beklenti.json`.
