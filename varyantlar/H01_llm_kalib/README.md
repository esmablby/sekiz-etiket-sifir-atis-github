# H01 — `H01_llm_kalib_u400` (LLM0 log-uzayı sınıf-önsel kalibrasyonu)

**Ebeveynden farkı (tek cümle):** `baseline_llm0`'ın karar kuralı `argmax_c s_c` yerine `argmax_c [s_c − b_c]`,
b = U_k (aynı setin `unlabeled_2000`'inden 400 örnek, gold yok) üzerindeki ham log-skor ortalaması.

- Girdi: ALT-1 önbelleği (`WS/onbellek/llm0`, sha256 doğrulanır). Model çağrısı yok (< 1 dk).
- "Seed" k = U bölüntü bloğu k (`RandomState(1234).permutation(2000)[400k:400(k+1)]`).
- metrics: standart (`val_acc_<set>`, `val_f1macro_<set>`, `val_acc_ort`, `alt_grup`, `val_cogunluk_orani_<set>`,
  `egitim_sure_sn`=0, `cikarim_sure_sn`=ALT-1 val süresi, `kalib_ek_cikarim_sn`), kola özgü `h01_val_acc_*`,
  `val_acc_ham_<set>`/`h01_delta_*` (aynı satırlarda eşleştirilmiş), `val_ece_*`, `val_tv_*`, `kalib_onsel_<set>_<c>`,
  `kalib_onsel_std5_<set>`.
- Kart denetimleri: (a) `denetim_gold_dosya_erisim`/`denetim_test_dosya_erisim` (audit hook; `dosya_erisim.json`),
  (b) `denetim_u_kesisim_val_<set>` (metin), `denetim_u_kesisim_test_manifest_<set>` (test AÇILMAZ, manifestten),
  (c) `denetim_onbellek_ebeveyn_uyum_<set>`/`_maxdp_`, (d) `abl_icerikserbest_*`, (e) `abl_negkontrol_*_agnews`
  (SST-2 U'sundan önsel). Ablasyonlar A1 `abl_aritmetik_*`, A3 `abl_u{10,50,100,400,2000}_*` — seçimde kullanılmaz.

```powershell
& $PY varyantlar\H01_llm_kalib\kalibre.py --alt-kume 0 --seed 0 --out <RUN_DIR> [--limit 20] [--onbellek DIR]
```
