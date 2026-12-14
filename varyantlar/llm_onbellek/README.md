# ALT-1 — `alt1_onbellek` (ham LLM0 log-olasılık önbelleği)

**Ebeveynden farkı:** `baseline_llm0` ile aynı puanlama yolu (model/rev, prompt_v1, sohbet şablonu, batch 8 sola dolgu,
position_ids, fp32, 4 thread); fark yalnız ÇIKTI: tahmin yerine ham float64 N×K etiket log-olasılıkları kalıcı önbelleğe
yazılır ve val'e ek olarak `unlabeled_2000` (×4 set), içerik-serbest girdiler ("N/A", "", "[MASK]") ve AG için
SST-2 U bloğu-0 (H01 negatif kontrol (e), 400 metin) puanlanır. `scripts/` değişmedi.

- Kalıcı önbellek (aşama 3): `WS/onbellek/llm0/` → `logp_<set>_{val,u2000,icerikserbest}.npy`, `idx_*.npy`,
  `logp_agnews_negkontrol_sst2.npy`, `onbellek_<set>.json` (sha256, süreler, ebeveyn uyumu, imza).
- Limitli koşum (duman/ön-uçuş): önbellek `{RUN_DIR}/onbellek/` (geçici; kalıcıya dokunmaz).
- Öz-denetim: `val_argmax_ebeveyn_uyum_<set>` (eşik ≥ 0.995, H01 öldürme (iii)), `val_prob_maxfark_ebeveyn_<set>`
  (tam val'de ebeveynle aynı toplu-iş bileşimi → < 1e-5 beklenir; limitli alt kümede toplu-iş bileşimi farklı olduğundan
  ~1e-5 düzeyinde fark normaldir, ebeveynin kendi `determinizm_max_fark_toplu_bilesim` = 1.3e-4).
- `--devam`: imzası aynı tamamlanmış set yeniden puanlanmaz (4.9 sa'lik koşum kesilirse kaldığı yerden).

```powershell
& $PY varyantlar\llm_onbellek\llm_skor_onbellek.py --out <RUN_DIR> --devam                     # tam → WS\onbellek\llm0
& $PY varyantlar\llm_onbellek\llm_skor_onbellek.py --out <RUN_DIR> --limit-val 20 --limit-u 20 # duman
```
`ortak_onbellek.py`: H01/H02/H03'ün paylaştığı yardımcılar (U bölüntüsü RandomState(1234).permutation(2000) → 5×400,
tabakalı indeks = `ortak.degerlendirme_verisi` ile aynı algoritma, dosya-erişim audit hook'u, ebeveyn run id'leri).
