# K5_test — test kilidinin tek açılışı (kuyruk `k5-test`)

**Ebeveynden farkı (tek cümle):** eğitim/puanlama ebeveynle aynı kod ve aynı seed'lerle yeniden yürütülür; yalnız
etiketsiz test metinleri üzerinde tahmin üretilir, val yeniden-üretimi denetlenir ve (yalnız aşama 3) test etiketleriyle metrik hesaplanır.

| Betik | Varyant(lar) | Ne yapar |
|---|---|---|
| `test_hazirla.py` | — | Bir kez (kuyruk hazırlanırken): `data/<set>/test_metin.jsonl` (yalnız metin) + `data/agnews/test_alt1000_idx.json` (tabakasız, seed 1234) + `test_metin_manifest.json` (sha256). `--kontrol` ile doğrular |
| `sf_test_kos.py` | `baseline_setfit-test`, `H03_sifir_etiket_pl8-test` | `scripts/rakip_kos.main()` / `H02_hibrit_pl/hibrit_kos.main()` değiştirilmeden çağrılır; iki kanca (model yakalama + `ortak.preds_yaz` sonrası test çıkarımı, ckpt kaydet/yeniden-yükle). Val yeniden-üretim ↔ aşama-3 ebeveyn preds |
| `llm_test_skor.py` | `baseline_llm0-test` (v1, 4 set tam), `H05_prompt_v{2..5}-test` (SST-2/CR/TREC tam + AG alt1000) | ALT-1 puanlama kopyası; val tabakalı alt küme yeniden puanlanıp val önbelleğiyle karşılaştırılır; ham log-prob test önbelleği `onbellek/llm0_test`, `onbellek/llm0_p{k}_test`; kalibre = U0[:100] |
| `h01_test.py` | `H01_llm_kalib_u400-test` (k=0..4) | Model çağrısı yok: v1 test önbelleği − U_k (400) önseli |
| `k5_ortak.py` | — | etiketsiz okuyucu, etiketli okuyucu (yalnız `--test-etiket 1`), alt1000, metrikler, `kol_kopya` |
| `beklenti_uret.py` | — | val koşumlarından test bantları → `beklenti_bantlari.json` |
| `kuyruk_kur.py` | — | `kuyruk.py ekle` ile `kuyruk/k5-test.jsonl` + `k5-test.beklenti.json` + `k5-test.kural.json` (üzerine yazmaz) |

**Test etiketi:** `--test-etiket 0` (aşama 1–2) → `test.jsonl` açılmaz (`denetim_etiketli_testjsonl_erisim = 0`). `--test-etiket 1`
yalnız `-test` sonekli varyant ve limitsiz koşumda, tahminler yazıldıktan sonra. Checkpoint'ler: `%LOCALAPPDATA%\dz\1-9\ckpt\<varyant>\s<k>\<set>\`.

```powershell
& $PY varyantlar\K5_test\sf_test_kos.py --mod setfit --seed 0 --varyant baseline_setfit-test --test-etiket 0 --setler sst2 --test-limit 20 --out <DIR>
& $PY varyantlar\K5_test\llm_test_skor.py --prompt scripts\prompts\prompt_v1.json --sha <v1 sha> --varyant baseline_llm0-test --kol llm1 `
    --onbellek-val onbellek\llm0 --onbellek-test <DIR> --test-etiket 0 --val-denetim-n 8 --test-limit 8 --out <DIR>
& $PY varyantlar\K5_test\h01_test.py --alt-kume 0 --varyant H01_llm_kalib_u400-test --onbellek-test <DIR> --test-etiket 0 --out <DIR>
```
Plan ve istatistik: `sonuclar/k5-test-plani.md`.
