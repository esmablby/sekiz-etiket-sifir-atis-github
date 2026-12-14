# Bütçe / deney kaydı tablosu (makale için sonradan eklendi)

*Üretim: `varyantlar/K6_makale/butce_tablosu.py` · 2026-10-23 03:59 · 0.1 s · deney-gelistirici (K6). Kaynak: `runs/*/config.json` (`kuyruk`, `asama`, `varyant`) + `runs/*/.done` (`rc`, `sure_sn`). CPU-sa = damga `sure_sn` (duvar saati) / 3600; tek makine, `--paralel 1`. Makine/kullanıcı bilgisi içermez.*

Koşum dizini (config.json taşıyan): 110; `.done` damgalı: 110; rc=0: 105. Damgasız dizinler 0 sn sayılır (süre bilinmiyor). Koşum olmayan dizin (atlandı): kuyruklar.

## 1. Faz / tur toplamları

| faz | koşum | rc=0 | rc dağılımı | CPU-sa (tüm damgalar) | CPU-sa (rc=0) | aşama 1 / 2 / 3 CPU-sa |
|---|---|---|---|---|---|---|
| K3 baseline/replikasyon | 14 | 14 | 0:14 | 4.61 | 4.61 | 0.27 / 1.35 / 2.99 |
| K4 tur 1 | 25 | 25 | 0:25 | 12.48 | 12.48 | 0.26 / 1.64 / 10.58 |
| K4 tur 2 | 32 | 30 | 0:30, 96:2 | 6.46 | 6.46 | 0.58 / 0.75 / 5.13 |
| K5 test | 39 | 36 | -1:1, 0:36, 96:2 | 21.41 | 18.98 | 0.20 / 1.09 / 20.12 |
| **toplam** | 110 | 105 | | **44.95** | 42.53 | |

## 2. Günlük bütçe sayacıyla karşılaştırma (`gunluk/deney-gunlugu.md` §Bütçe sayacı)

| kalem | günlük | bu tablo (Σ sure_sn) | fark |
|---|---|---|---|
| K4 tur 1 (CPU-sa) | 12.48 | 12.48 | +0.00 |
| K4 tur 2 (CPU-sa) | 6.40 | 6.46 | +0.06 |
| K5 test (CPU-sa) | 21.41 | 21.41 | -0.00 |
| K4+K5 toplam (CPU-sa) | 40.30 | 40.34 | +0.04 |
| ALT-1 (tur1-alt1) kuyruğu (s) | 20243 | 20242 | -1 |
| tur1 kuyruğu (s) | 24695 | 24691 | -4 |
| tur2-v2 kuyruğu (s) | 18453 | 18452 | -1 |

Bu tablo her fazın TÜM damgalı koşumlarını (duman/ön-uçuş, yarım, yetim ve kesilmiş dahil) toplar. Günlüğün tur 2 kalemi tahmini alt kalemler (≈0.1 duman + ≈1.2 aşama 1–2 + 5.13) içerdiğinden +0.06 fark yuvarlamadır. K3 baseline/replikasyon günlük sayacının (K4'ten itibaren) dışındadır; proje toplamına eklenince bu tablonun toplamı geçerlidir.

**K5 etiket farkı.** Geçerli test kümesi (aşama 3, kuyruk k5-test-v2…v5, rc=0; n=20) Σ sure_sn = **17.69 CPU-sa**. Günlükteki 21.41 değeri sayısal olarak K5 fazının TÜM damgalarının toplamına eşittir (21.41); yani günlükteki '20 geçerli aşama-3 koşumu, damga toplamı 21.41' ifadesinde 21.41, 20 geçerli koşumun değil, duman/ön-uçuş (k5-test aşama 1–2) ve yarım/kesik koşumlar dahil K5 toplamıdır (fark 3.71 CPU-sa). Bütçe toplamı (≈40.3) bu nedenle doğrudur; yalnız etiket düzeltilmelidir.

## 3. Kuyruk × aşama

| faz | kuyruk | aşama | koşum | rc dağılımı | CPU-sa | rc=0 CPU-sa | kuyruk açıklığı (sa) | varyant sayısı |
|---|---|---|---|---|---|---|---|---|
| K3 baseline/replikasyon | k3-baseline | 1 | 2 | 0:2 | 0.13 | 0.13 | 0.13 | 2 |
| K3 baseline/replikasyon | k3-baseline | 2 | 2 | 0:2 | 0.67 | 0.67 | 0.67 | 2 |
| K3 baseline/replikasyon | k3-baseline-v2 | 1 | 2 | 0:2 | 0.14 | 0.14 | 0.14 | 2 |
| K3 baseline/replikasyon | k3-baseline-v2 | 2 | 2 | 0:2 | 0.68 | 0.68 | 0.68 | 2 |
| K3 baseline/replikasyon | k3-baseline-v2 | 3 | 6 | 0:6 | 2.99 | 2.99 | 2.99 | 2 |
| K4 tur 1 | tur1 | 1 | 3 | 0:3 | 0.15 | 0.15 | 0.15 | 3 |
| K4 tur 1 | tur1 | 2 | 4 | 0:4 | 1.16 | 1.16 | 1.16 | 3 |
| K4 tur 1 | tur1 | 3 | 15 | 0:15 | 5.54 | 5.54 | 5.54 | 3 |
| K4 tur 1 | tur1-alt1 | 1 | 1 | 0:1 | 0.11 | 0.11 | 0.11 | 1 |
| K4 tur 1 | tur1-alt1 | 2 | 1 | 0:1 | 0.48 | 0.48 | 0.48 | 1 |
| K4 tur 1 | tur1-alt1 | 3 | 1 | 0:1 | 5.04 | 5.04 | 5.04 | 1 |
| K4 tur 2 | tur2 | 1 | 5 | 0:5 | 0.47 | 0.47 | 0.47 | 5 |
| K4 tur 2 | tur2 | 2 | 4 | 0:4 | 0.75 | 0.75 | 0.75 | 4 |
| K4 tur 2 | tur2-fg | 1 | 5 | 0:5 | 0.11 | 0.11 | 0.13 | 5 |
| K4 tur 2 | tur2-h04 | 1 | 5 | 0:3; 96:2 | 0.00 | 0.00 | 0.01 | 3 |
| K4 tur 2 | tur2-h04-v2 | 1 | 3 | 0:3 | 0.00 | 0.00 | 0.00 | 3 |
| K4 tur 2 | tur2-h04-v2 | 2 | 1 | 0:1 | 0.00 | 0.00 | 0.00 | 1 |
| K4 tur 2 | tur2-h04-v2 | 3 | 5 | 0:5 | 0.00 | 0.00 | 0.00 | 1 |
| K4 tur 2 | tur2-v2 | 3 | 4 | 0:4 | 5.13 | 5.13 | 5.13 | 4 |
| K5 test | k5-test | 1 | 5 | 0:5 | 0.20 | 0.20 | 0.20 | 5 |
| K5 test | k5-test | 2 | 11 | 0:11 | 1.09 | 1.09 | 1.09 | 8 |
| K5 test | k5-test-v2 | 3 | 6 | 0:5; 96:1 | 2.90 | 2.90 | 3.05 | 2 |
| K5 test | k5-test-v3 | 3 | 12 | 0:11; 96:1 | 7.89 | 7.89 | 89.64 | 4 |
| K5 test | k5-test-v4 | 3 | 4 | -1:1; 0:3 | 6.89 | 4.46 | 6.89 | 4 |
| K5 test | k5-test-v5 | 3 | 1 | 0:1 | 2.45 | 2.45 | 2.45 | 1 |

rc: 0 = geçerli; 96 = yetim damga; −1 (4294967295) = kesildi; 'damga yok' = `.done` yazılmamış. Kuyruk açıklığı bekleme ve kullanıcı kesintilerini içerir; CPU-sa değildir.
