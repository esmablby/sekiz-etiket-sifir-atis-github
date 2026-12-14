# K6_makale — makale için sonradan eklendi (deney-gelistirici, makale-uret Faz 1.5, 2026-10-23)

**Ebeveynden farkı (tek cümle):** yeni koşum, model çağrısı ya da eğitim YOK; mevcut `runs/*` çıktıları (`preds_test_*.jsonl`,
`metrics.json`, `config.json`, `.done`) üzerinde CPU-ucuz son işlem yapan ek betikler. Mevcut betik ve sonuç dosyaları değiştirilmedi.

| Betik | Ne yapar | Çıktı (`sonuclar/`) | Süre |
|---|---|---|---|
| `k6_ortak.py` | ortak yardımcılar; geçerli test koşumu tanımını `K5_test/k5_analiz.gecerli_test_kosumlari`'dan içe aktarır | — | — |
| `hata_kirilim_test.py` | test hata kırılımı: set × sınıf recall, tahmin oranı, çoğunluk oranı, TV, karışıklık matrisi; SF-8, H03, H01, LLM v1–v5 ham/kalibre; metrics.json ile çapraz doğrulama | `hata-kirilim-test.csv`, `.md`, `hata-kirilim-test-karisiklik.json` | ≈2 s |
| `nitel_ornek_sec.py` | nitel panel örnekleri, betik başında yazılı ölçütle tohumlu (20261023) seçim + kategori boyutları | `nitel-ornekler.md`, `.json` | <1 s |
| `butce_tablosu.py` | faz/tur/kuyruk × aşama CPU-sa, koşum sayısı, rc dağılımı; günlük bütçe sayacıyla karşılaştırma | `butce-tablosu.csv`, `.md` | <1 s |

Çalıştırma (DWS kökünde): `$env:PYTHONUTF8="1"; & $PY varyantlar\K6_makale\<betik>.py`

## Ek — hakem tur 1 (kanit-cikarici, 2026-10-23)

**makale için sonradan eklendi — hakem tur 1, plan dışı betimsel.** Test kilidi açıldıktan SONRA, hakem raporu
(`makale_workspace/sekiz-etiket-sifir-atis/notes/review.md`) üzerine yazıldı. Model çağrısı / eğitim / yeni koşum yok; seçim/ayar
yok; ön-kayıtlı hükümler değişmez. Her sayı "plan dışı, betimsel" etiketlidir.

| Betik | Ne yapar | Çıktı (`sonuclar/`) | Süre |
|---|---|---|---|
| `revizyon2_analiz.py` | **hakem tur 2, plan dışı betimsel** (2026-10-23; model çağrısı / eğitim / koşum yok). A (T2-0.1): A1 (aritmetik önsel) ve H01 (log-ortalama) sonrası test tahmin dağılımı (çoğunluk/World payı, TV), aritmetik ve geometrik önsel vektörleri, log-genişlik, A1↔H01 değişen tahmin sayısı, doyum payı; B (T2-0.2): TREC D_k (fewshot_8_seed{k}) ABBR/DESC "What is…/stand for/mean/full form" kalıp sayıları, val/test DESC kalıp dağılımı, SF-8 DESC→ABBR atamalarının kalıp dökümü; C (T2-4.3): tab_ablasyon k'dan bağımsız satırların etkin n'i. revizyon1_analiz.py yardımcılarını içe aktarır; 24 yeniden-üretim kontrolü (H01 test tahminleri, A1 test doğruluğu, DESC→ABBR sayıları) | `revizyon2-analiz.json`, `.md` | ≈2 s |
| `revizyon1_analiz.py` | A: P1/P2/P3b/E_v1kal/E_4şablon set düzeyi iki düzeyli bootstrap (k5 §EK yöntemi, rng 20261020; duyarlılık 20261019); B: A1 (aritmetik önsel ≈ BC) ve A2 (içerik-serbest) testte, v1 önbelleğinden; C: TREC val→test mekanizması (kalibrasyon kazancı, seed std, SF-8 sınıf recall'u seed başına, karışım/sınıf-içi ayrıştırması, ham yığılma); D: H01 negatif kontrol tanımı (etkin n); F: doğrulama bloğu örnek-bootstrap GA'sı. 60 yeniden-üretim kontrolü (H01 test tahminleri, A1/A2/negatif kontrol val metrikleri, k5 iki düzeyli ort GA'ları birebir) | `revizyon1-analiz.json`, `.md` | ≈23 s |