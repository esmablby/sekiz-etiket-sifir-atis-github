# H05 — `H05_prompt_v{2..5}` (prompt/verbalizer duyarlılığı, RAPOR kartı; seçim yok)

**Ebeveynden farkı (tek cümle):** `baseline_llm0` puanlama yolunun aynısı, yalnız prompt metni v1 yerine kartta birebir
yazılı v2–v5 şablonlarından biri (`prompt_v{2..5}.json`, sha256'lar `kuyruk/tur2.beklenti.json` → `_prompt_sha256`).

- `prompt_skor.py`: `varyantlar/llm_onbellek/llm_skor_onbellek.main()`'i DEĞİŞTİRMEDEN çağırır; yalnız `llm_zeroshot.PROMPT`,
  `llm_zeroshot.mesajlar` (soru/soru5 alanları, system=null → sistem mesajı yok), U alt kümesi (U0[:n]) ve AG negatif
  kontrolü yamalanır. Önbellek: tam koşumda `onbellek/llm0_p{2..5}/logp_<set>_{val,u100,icerikserbest}.npy` + manifest.
  Sonra metrics'e kalibre (`kal_val_acc_*`, önsel U0[:n]), ECE/TV, A1 `abl_icerikserbest_*`, A2 `abl_uzunluk_norm_*`,
  G1 (`g1_*`, yalnız v1 yolu), G2 (`g2_min_etiket_kutlesi`, `g2_acik`), prompt jeton sayısı eklenir. `val_acc_*` = ham.
- v2'de çok-jetonlu etiketler var ("terrible" 2, "Abbreviation" 3, "Sci/Tech" 3) → ALT-1 yedek yolu (toplam log-olasılık,
  örnek başına ayrı ileri geçiş) → v2 ≈ 2.8× yavaş.
- v3 düşük etiket kütlesi (G2) koşumdan önce teşhis edildi: `sonuclar/h05-duman.md`; v3 satırları `--g2-teshis` taşır.
- `duyarlilik_rapor.py`: 5 şablon (v1 önbellekten, U0[:100] ile) × 4 set ham/kalibre, E1–E5, İNCELE/KIRMIZI, sonuç sınıfı
  → `sonuclar/h05-prompt-duyarlilik.md`. Model çağrısı yok.

```powershell
& $PY varyantlar\H05_prompt\prompt_skor.py --prompt varyantlar\H05_prompt\prompt_v2.json --sha <hex> --varyant H05_prompt_v2 `
    --u-n 100 --onbellek onbellek\llm0_p2 --out <RUN_DIR> [--limit-val 20] [--setler sst2] [--g2-teshis "<not>"]
& $PY varyantlar\H05_prompt\duyarlilik_rapor.py --kuyruk tur2 --asama 3
```
Kuyruk: `kuyruk/tur2.jsonl` (13 satır: aşama 1 ×5, 2 ×4, 3 ×4), beklenti `tur2.beklenti.json`, kural `tur2.kural.json`.
