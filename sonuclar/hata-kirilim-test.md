# Test hata kırılımı — ham vs kalibre vs SetFit (makale için sonradan eklendi)

*Üretim: `varyantlar/K6_makale/hata_kirilim_test.py` · 2026-10-23 03:56 · 1.6 s CPU · deney-gelistirici (K6, makale-uret Faz 1.5). Model çağrısı yok. Kaynak: 20 geçerli test koşumunun `preds_test_<set>.jsonl` dosyaları (k5_analiz tanımı: aşama 3, kuyruk k5-test-v2…v5, rc=0).*

Tanımlar: recall = sınıf içi doğruluk; tahmin oranı = kolun o sınıfı tahmin etme payı; çoğunluk oranı = en sık tahmin edilen sınıfın payı; TV = ½·Σ_c |p̂_tahmin(c) − p̂_gold(c)|. Çok birimli kollar (SF-8, H03: 5 seed; H01: 5 alt küme) birim başına hesaplanıp ortalanır (± = birimler arası std). Kalibre = `pred_kal` (U0[:100] önseli; H01'de U400_k).

## 1. AG News (tam test, n=7600) — 'World' yığılması ve kalibrasyon

| kol | acc | çoğunluk oranı (sınıf) | TV(tahmin, gold) | tahmin oranı World | tahmin oranı Sports | tahmin oranı Business | tahmin oranı Sci/Tech | recall World | recall Sports | recall Business | recall Sci/Tech |
|---|---|---|---|---|---|---|---|---|---|---|---|
| SetFit 8-shot (5 seed ort.) | 0.817±0.041 | 0.308±0.048 (Business, 2/5) | 0.074±0.057 | 0.264±0.067 | 0.269±0.015 | 0.256±0.059 | 0.210±0.040 | 0.853±0.060 | 0.974±0.012 | 0.767±0.107 | 0.672±0.128 |
| H03 sıfır-etiket damıtma (5 seed ort.) | 0.839±0.009 | 0.289±0.008 (Business, 4/5) | 0.074±0.016 | 0.270±0.012 | 0.269±0.014 | 0.285±0.013 | 0.176±0.016 | 0.894±0.013 | 0.979±0.009 | 0.860±0.017 | 0.623±0.047 |
| H01 kalibre U400_k (5 alt küme ort.) | 0.845±0.002 | 0.276±0.004 (World, 4/5) | 0.049±0.002 | 0.276±0.004 | 0.271±0.002 | 0.253±0.003 | 0.201±0.002 | 0.883±0.004 | 0.985±0.001 | 0.812±0.007 | 0.698±0.006 |
| LLM v1 ham | 0.572 | 0.619 (World) | 0.369 | 0.619 | 0.097 | 0.153 | 0.131 | 0.965 | 0.377 | 0.481 | 0.466 |
| LLM v1 kalibre U0[:100] | 0.835 | 0.285 (World) | 0.068 | 0.285 | 0.273 | 0.260 | 0.182 | 0.892 | 0.985 | 0.815 | 0.647 |
| (gold oranı) | | | | 0.250 | 0.250 | 0.250 | 0.250 | | | | |

Ham → kalibre (v1): World tahmin oranı 0.619 → 0.285; çoğunluk oranı 0.619 → 0.285; TV 0.369 → 0.068; acc 0.572 → 0.835. Recall: World 0.965 → 0.892, Sports 0.377 → 0.985, Business 0.481 → 0.815, Sci/Tech 0.466 → 0.647.

### 1b. AG News alt1000 (n=1000) — 5 şablon ham/kalibre (v2–v5 yalnız bu ölçekte puanlandı)

| kol | acc | çoğunluk oranı (sınıf) | TV | tahmin World | tahmin Sports | tahmin Business | tahmin Sci/Tech |
|---|---|---|---|---|---|---|---|
| SetFit 8-shot (5 seed ort.) | 0.819±0.045 | 0.310±0.050 (Sports) | 0.076±0.059 | 0.275±0.066 | 0.278±0.015 | 0.246±0.062 | 0.201±0.040 |
| H03 sıfır-etiket damıtma (5 seed ort.) | 0.829±0.012 | 0.295±0.008 (World) | 0.086±0.016 | 0.288±0.012 | 0.280±0.014 | 0.271±0.010 | 0.161±0.016 |
| H01 kalibre U400_k (5 alt küme ort.) | 0.842±0.003 | 0.287±0.004 (World) | 0.058±0.004 | 0.287±0.005 | 0.281±0.002 | 0.239±0.003 | 0.193±0.001 |
| LLM v1 ham | 0.567 | 0.621 (World) | 0.374 | 0.621 | 0.104 | 0.145 | 0.130 |
| LLM v1 kalibre U0[:100] | 0.833 | 0.296 (World) | 0.076 | 0.296 | 0.281 | 0.252 | 0.171 |
| LLM v2 ham | 0.466 | 0.691 (World) | 0.444 | 0.691 | 0.099 | 0.200 | 0.010 |
| LLM v2 kalibre U0[:100] | 0.808 | 0.295 (Business) | 0.085 | 0.270 | 0.273 | 0.295 | 0.162 |
| LLM v3 ham | 0.785 | 0.355 (World) | 0.109 | 0.355 | 0.234 | 0.244 | 0.167 |
| LLM v3 kalibre U0[:100] | 0.811 | 0.293 (World) | 0.092 | 0.293 | 0.292 | 0.260 | 0.155 |
| LLM v4 ham | 0.859 | 0.302 (World) | 0.073 | 0.302 | 0.267 | 0.257 | 0.174 |
| LLM v4 kalibre U0[:100] | 0.862 | 0.309 (World) | 0.067 | 0.309 | 0.268 | 0.238 | 0.185 |
| LLM v5 ham [oracle-şablon] | 0.873 | 0.315 (Business) | 0.083 | 0.232 | 0.274 | 0.315 | 0.179 |
| LLM v5 kalibre U0[:100] [oracle-şablon] | 0.884 | 0.276 (Sports) | 0.050 | 0.265 | 0.276 | 0.262 | 0.197 |

## 2. TREC-6 (test, n=500) — sınıf başı recall ve tahmin oranı

Gold oranı: DESC 0.276 (n=138), ENTY 0.188 (n=94), ABBR 0.018 (n=9), HUM 0.130 (n=65), NUM 0.226 (n=113), LOC 0.162 (n=81). ABBR n=9: sınıf düzeyinde yorumlanamaz.

| kol | acc | çoğunluk (sınıf) | TV | recall DESC | recall ENTY | recall ABBR | recall HUM | recall NUM | recall LOC | tahmin DESC | tahmin ENTY | tahmin ABBR | tahmin HUM | tahmin NUM | tahmin LOC |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| SetFit 8-shot (5 seed ort.) | 0.752±0.080 | 0.260±0.021 (DESC) | 0.184±0.090 | 0.504±0.341 | 0.621±0.138 | 0.889±0.136 | 0.877±0.039 | 0.919±0.129 | 0.980±0.014 | 0.168 | 0.136 | 0.159 | 0.125 | 0.226 | 0.186 |
| H03 sıfır-etiket damıtma (5 seed ort.) | 0.640±0.063 | 0.356±0.052 (ENTY) | 0.241±0.055 | 0.464±0.227 | 0.753±0.038 | 0.800±0.050 | 0.855±0.023 | 0.547±0.019 | 0.746±0.048 | 0.138 | 0.356 | 0.069 | 0.144 | 0.135 | 0.158 |
| H01 kalibre U400_k (5 alt küme ort.) | 0.748±0.010 | 0.274±0.015 (DESC) | 0.120±0.016 | 0.751±0.029 | 0.455±0.020 | 0.889±0.000 | 0.809±0.008 | 0.793±0.048 | 0.958±0.007 | 0.274 | 0.137 | 0.088 | 0.107 | 0.187 | 0.207 |
| LLM v1 ham | 0.682 | 0.350 (DESC) | 0.152 | 0.783 | 0.606 | 0.778 | 0.831 | 0.372 | 0.901 | 0.350 | 0.200 | 0.018 | 0.120 | 0.084 | 0.228 |
| LLM v1 kalibre U0[:100] | 0.754 | 0.242 (DESC) | 0.094 | 0.681 | 0.500 | 0.889 | 0.815 | 0.876 | 0.938 | 0.242 | 0.166 | 0.094 | 0.108 | 0.210 | 0.180 |
| LLM v2 ham | 0.698 | 0.284 (DESC) | 0.126 | 0.703 | 0.628 | 0.556 | 0.877 | 0.478 | 0.951 | 0.284 | 0.224 | 0.012 | 0.128 | 0.108 | 0.244 |
| LLM v2 kalibre U0[:100] | 0.778 | 0.276 (DESC) | 0.086 | 0.783 | 0.436 | 0.889 | 0.892 | 0.858 | 0.951 | 0.276 | 0.130 | 0.068 | 0.126 | 0.202 | 0.198 |
| LLM v3 ham | 0.508 | 0.390 (DESC) | 0.366 | 0.993 | 0.351 | 0.000 | 0.800 | 0.062 | 0.309 | 0.390 | 0.164 | 0.000 | 0.382 | 0.014 | 0.050 |
| LLM v3 kalibre U0[:100] | 0.730 | 0.334 (DESC) | 0.128 | 0.935 | 0.287 | 1.000 | 0.415 | 0.912 | 0.864 | 0.334 | 0.140 | 0.076 | 0.056 | 0.220 | 0.174 |
| LLM v4 ham | 0.590 | 0.482 (DESC) | 0.266 | 0.993 | 0.383 | 0.778 | 0.154 | 0.301 | 0.877 | 0.482 | 0.248 | 0.016 | 0.024 | 0.068 | 0.162 |
| LLM v4 kalibre U0[:100] | 0.754 | 0.378 (DESC) | 0.160 | 0.971 | 0.415 | 0.889 | 0.800 | 0.593 | 0.951 | 0.378 | 0.114 | 0.028 | 0.132 | 0.140 | 0.208 |
| LLM v5 ham [oracle-şablon] | 0.804 | 0.238 (DESC) | 0.070 | 0.804 | 0.649 | 0.889 | 0.815 | 0.788 | 0.988 | 0.238 | 0.186 | 0.020 | 0.132 | 0.196 | 0.228 |
| LLM v5 kalibre U0[:100] [oracle-şablon] | 0.792 | 0.298 (DESC) | 0.110 | 0.884 | 0.404 | 0.889 | 0.800 | 0.858 | 0.975 | 0.298 | 0.098 | 0.052 | 0.116 | 0.220 | 0.216 |

## 3. SST-2 ve CR (ikili) — özet

| kol | SST-2 acc | SST-2 çoğunluk | SST-2 TV | SST-2 recall neg/pos | CR acc | CR çoğunluk | CR TV | CR recall neg/pos |
|---|---|---|---|---|---|---|---|---|
| SetFit 8-shot (5 seed ort.) | 0.866±0.029 | 0.548±0.053 | 0.048±0.053 | 0.872/0.859 | 0.890±0.015 | 0.618±0.072 | 0.057±0.035 | 0.858/0.909 |
| H03 sıfır-etiket damıtma (5 seed ort.) | 0.866±0.018 | 0.553±0.040 | 0.053±0.041 | 0.840/0.892 | 0.884±0.029 | 0.595±0.045 | 0.045±0.062 | 0.897/0.876 |
| H01 kalibre U400_k (5 alt küme ort.) | 0.864±0.002 | 0.633±0.002 | 0.132±0.002 | 0.996/0.731 | 0.865±0.008 | 0.511±0.006 | 0.110±0.008 | 0.968/0.802 |
| LLM v1 ham | 0.765 | 0.735 | 0.234 | 0.999/0.530 | 0.846 | 0.513 | 0.133 | 0.972/0.769 |
| LLM v1 kalibre U0[:100] | 0.863 | 0.633 | 0.132 | 0.996/0.730 | 0.851 | 0.505 | 0.125 | 0.969/0.779 |
| LLM v2 ham | 0.917 | 0.560 | 0.059 | 0.976/0.858 | 0.880 | 0.583 | 0.037 | 0.892/0.874 |
| LLM v2 kalibre U0[:100] | 0.920 | 0.557 | 0.056 | 0.976/0.864 | 0.853 | 0.513 | 0.108 | 0.948/0.794 |
| LLM v3 ham | 0.893 | 0.604 | 0.103 | 0.996/0.790 | 0.910 | 0.594 | 0.027 | 0.916/0.906 |
| LLM v3 kalibre U0[:100] | 0.923 | 0.573 | 0.072 | 0.995/0.850 | 0.899 | 0.562 | 0.058 | 0.944/0.872 |
| LLM v4 ham | 0.731 | 0.768 | 0.267 | 0.999/0.463 | 0.733 | 0.641 | 0.262 | 0.993/0.574 |
| LLM v4 kalibre U0[:100] | 0.863 | 0.627 | 0.126 | 0.989/0.736 | 0.780 | 0.590 | 0.210 | 0.986/0.653 |
| LLM v5 ham [oracle-şablon] | 0.915 | 0.568 | 0.068 | 0.982/0.847 | 0.900 | 0.579 | 0.041 | 0.923/0.887 |
| LLM v5 kalibre U0[:100] [oracle-şablon] | 0.917 | 0.555 | 0.054 | 0.971/0.862 | 0.895 | 0.563 | 0.057 | 0.937/0.869 |

## 4. Karışıklık matrisleri (satır = gold, sütun = tahmin; SF-8 için 5 seed ortalama sayım)

**AG News — LLM v1 ham**

| gold \ tahmin | World | Sports | Business | Sci/Tech |
|---|---|---|---|---|
| World | 1833 | 15 | 40 | 12 |
| Sports | 1171 | 716 | 12 | 1 |
| Business | 892 | 0 | 913 | 95 |
| Sci/Tech | 810 | 5 | 199 | 886 |

**AG News — LLM v1 kalibre U0[:100]**

| gold \ tahmin | World | Sports | Business | Sci/Tech |
|---|---|---|---|---|
| World | 1694 | 81 | 86 | 39 |
| Sports | 23 | 1872 | 5 | 0 |
| Business | 203 | 31 | 1549 | 117 |
| Sci/Tech | 245 | 89 | 337 | 1229 |

**AG News — H01 kalibre U400_k (5 alt küme ort.)**

| gold \ tahmin | World | Sports | Business | Sci/Tech |
|---|---|---|---|---|
| World | 1678 | 82.8 | 88.8 | 50.4 |
| Sports | 21.6 | 1872.4 | 5 | 1 |
| Business | 182.6 | 29.2 | 1542.4 | 145.8 |
| Sci/Tech | 212.4 | 74.6 | 286 | 1327 |

**AG News — SetFit 8-shot (5 seed ort.)**

| gold \ tahmin | World | Sports | Business | Sci/Tech |
|---|---|---|---|---|
| World | 1621 | 87 | 123 | 69 |
| Sports | 23.4 | 1850.8 | 20.6 | 5.2 |
| Business | 152 | 42.4 | 1458 | 247.6 |
| Sci/Tech | 213.4 | 66 | 343.8 | 1276.8 |

**TREC-6 — LLM v1 ham**

| gold \ tahmin | DESC | ENTY | ABBR | HUM | NUM | LOC |
|---|---|---|---|---|---|---|
| DESC | 108 | 28 | 1 | 1 | 0 | 0 |
| ENTY | 31 | 57 | 1 | 1 | 0 | 4 |
| ABBR | 1 | 1 | 7 | 0 | 0 | 0 |
| HUM | 1 | 9 | 0 | 54 | 0 | 1 |
| NUM | 31 | 0 | 0 | 4 | 42 | 36 |
| LOC | 3 | 5 | 0 | 0 | 0 | 73 |

**TREC-6 — LLM v1 kalibre U0[:100]**

| gold \ tahmin | DESC | ENTY | ABBR | HUM | NUM | LOC |
|---|---|---|---|---|---|---|
| DESC | 94 | 25 | 18 | 1 | 0 | 0 |
| ENTY | 22 | 47 | 17 | 0 | 5 | 3 |
| ABBR | 1 | 0 | 8 | 0 | 0 | 0 |
| HUM | 0 | 9 | 2 | 53 | 0 | 1 |
| NUM | 3 | 0 | 1 | 0 | 99 | 10 |
| LOC | 1 | 2 | 1 | 0 | 1 | 76 |

**TREC-6 — SetFit 8-shot (5 seed ort.)**

| gold \ tahmin | DESC | ENTY | ABBR | HUM | NUM | LOC |
|---|---|---|---|---|---|---|
| DESC | 69.6 | 2.2 | 63.4 | 0.2 | 2.4 | 0.2 |
| ENTY | 12.4 | 58.4 | 7.4 | 2.8 | 6.4 | 6.6 |
| ABBR | 0.8 | 0.2 | 8 | 0 | 0 | 0 |
| HUM | 0.2 | 4.6 | 0.6 | 57 | 0.2 | 2.4 |
| NUM | 0.6 | 1.4 | 0 | 2.6 | 103.8 | 4.6 |
| LOC | 0.2 | 1.4 | 0 | 0 | 0 | 79.4 |

**TREC-6 — H03 sıfır-etiket damıtma (5 seed ort.)**

| gold \ tahmin | DESC | ENTY | ABBR | HUM | NUM | LOC |
|---|---|---|---|---|---|---|
| DESC | 64 | 55.6 | 13.8 | 1.2 | 3 | 0.4 |
| ENTY | 4.2 | 70.8 | 13.4 | 1.8 | 2.6 | 1.2 |
| ABBR | 0.8 | 1 | 7.2 | 0 | 0 | 0 |
| HUM | 0 | 8.8 | 0.2 | 55.6 | 0 | 0.4 |
| NUM | 0 | 21.2 | 0 | 13.2 | 61.8 | 16.8 |
| LOC | 0 | 20.6 | 0 | 0 | 0 | 60.4 |

Tüm kollar × birimler için matrisler: `sonuclar/hata-kirilim-test-karisiklik.json`.

## 5. Çapraz doğrulama

**(a) preds'ten yeniden hesap ↔ her koşumun `metrics.json`'u** (anahtar = önek + metrik + `_<set>` ya da `_agnews_alt1000`; önek `test_` ham/SF/H03/H01-kalibre, `kal_test_` LLM kalibre). Toplam 417 karşılaştırma, max |fark| = 0.00e+00.

| metrik | n karşılaştırma | max |fark| |
|---|---|---|
| acc | 117 | 0.00e+00 |
| cogunluk_orani | 100 | 0.00e+00 |
| tv | 100 | 0.00e+00 |
| tahmin_entropi | 100 | 0.00e+00 |

metrics.json'da bulunmayan anahtar sayısı: 51 (örn. v1/SF/H01'de `*_cogunluk_orani_agnews_alt1000`, `*_tv_agnews_alt1000` yazılmamış; bu birimler yalnız preds'ten hesaplanır).

**(b) TREC recall ↔ `k5-test-sonuc.json` → `EK_trec_karisim.satir[*].recall_test`:** SF-8 2.2e-16, H03 1.1e-16, H01_kal 1.1e-16, v1_ham 0.0e+00, v1_kal 0.0e+00, v2_ham 0.0e+00, v2_kal 0.0e+00, v3_ham 0.0e+00, v3_kal 0.0e+00, v4_ham 0.0e+00, v4_kal 0.0e+00, v5_ham 0.0e+00, v5_kal 0.0e+00 (max 2.2e-16).

**(c) Manifestteki özet sayılar** (`evidence/software_manifest.md`, 'Makale için olası eksikler' (a)):

| büyüklük | manifest (3 hane) | bu betik | fark |
|---|---|---|---|
| v1 ham AG çoğunluk oranı | 0.619 | 0.6192 | +0.0002 |
| v1 kal AG çoğunluk oranı | 0.285 | 0.2849 | -0.0001 |
| v1 ham AG TV | 0.369 | 0.3692 | +0.0002 |
| v1 kal AG TV | 0.068 | 0.0678 | -0.0002 |

Farklar yalnız 3 haneli yuvarlamadan; metrics.json değerleriyle birebir (bkz. (a)).
