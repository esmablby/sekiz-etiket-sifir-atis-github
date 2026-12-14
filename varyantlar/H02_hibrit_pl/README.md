# H02 `H02_hibrit_pl8` ve H03 `H03_sifir_etiket_pl8` (aynı betik, `--mod`)

**H02 ebeveynden farkı:** `baseline_setfit` seed k'nin eğitim listesi `fewshot_8_seed{k}` → `fewshot_8_seed{k} ∪ P_k`.
**H03 ebeveynden farkı:** eğitim listesi `fewshot_8_seed{k}` → yalnız `P_k` (0 insan etiketi).
Diğer her şey `scripts/rakip_kos.py`'den içe aktarılan sabitlerle aynı (mpnet rev 6cc9279c, R=20, epoch 1, lr 2e-5,
batch 16, max_len 256, warmup 0.1, LogReg başlık, seed=k bağlı).

- `pseudo_sec.py`: P_k = sınıf başına 8 ham-LLM0 sahte etiket (argmax=c, log-odds marjı azalan, ilk 16 → RandomState(k)
  ile 8; < 16 aday → havuz = tüm adaylar). Tam önbellekte `WS/data/<set>/pseudo_llm0_k8_seed{k}.jsonl` (+`.meta.json`);
  ilk koşum yazar, sonrakiler (H02↔H03) bayt-bayt aynı olduğunu assert eder. Gold açılmaz; P∩val=0 assert; P∩test =
  manifest U∩test (=0; test açılmaz).
- `pseudo_denetim.py`: saflık (gold'a göre) — yalnız analiz, hibrit_kos eğitim+değerlendirme BİTTİKTEN sonra ayrı
  süreçte çağırır → metrics `pseudo_dogruluk_<set>[_sinif_c]`.
- `hibrit_kos.py`: metrics = ebeveyn anahtarları + `n_pseudo_<set>`, `pseudo_sha256_<set>`, `pseudo_aday_<set>_<sınıf>`,
  `n_gold_egitim(_<set>)`, `h02_/h03_val_acc_*` (kola özgü), `egitim_sure_orani_ebeveyn` (H02 öldürme (iii) > 3×),
  `denetim_gold_dosya_erisim` (bu süreç; 0 olmalı).
- `--num-iterations` yalnız yerel kod-yolu dumanı içindir; kuyruk satırlarında kullanılmaz.

```powershell
& $PY varyantlar\H02_hibrit_pl\hibrit_kos.py --mod hibrit       --seed 0 --out <RUN_DIR>
& $PY varyantlar\H02_hibrit_pl\hibrit_kos.py --mod sifir_etiket --seed 0 --out <RUN_DIR>
```
