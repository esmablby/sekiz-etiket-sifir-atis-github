# K5 test planı. Test kilidi açılmadan donduruldu

*2026-10-19, deney-yurutucu (K5). Bu dosya `kuyruk/k5-test` başlatılmadan önce yazıldı. O ana kadar hiçbir test etiketi okunmadı.
Koşum sonrası değiştirilmez; sapmalar ayrı bir "Sapma" ekinde tarihli yazılır.
Dayanak: `orkestrasyon_durumu.md` (2026-10-19 03:20, K4→K5 kararı), `sonuclar/tahlil-tur2.md` §3b ve §6, `hipotezler/H01.md`, `H03.md`, `H05.md`.*

## 1. Dondurulan girdiler

| Öğe | Değer |
|---|---|
| Etiketsiz test metinleri | `data/<set>/test_metin.jsonl`: yalnız `{test_index, text}`. `varyantlar/K5_test/test_hazirla.py` üretti, sha256'lar `varyantlar/K5_test/test_metin_manifest.json` içinde. Kaynak `test.jsonl` sha256'ları `data_manifest.json` (K2) ile aynı |
| Test boyutları | SST-2 1821 · CR 753 · TREC 500 · AG 7600 |
| **AG alt1000** | `data/agnews/test_alt1000_idx.json`. **Tabakasız** seçim: `sorted(random.Random(1234).sample(range(7600), 1000))`. Seçim yalnız örnek sayısına bağlı, etiket okunmadı (AG testi 1900×4 dengeli). **sha256 `0e7a7a6c7cf4877f1abe99169fe43147dac1b3f1932bd8bc99b3f93d16e003e3`** |
| Prompt sha256 | v1 `f957129e…33e5` · v2 `73a16980…0097` · v3 `d90732ff…1631` · v4 `36936b95…44e2` · v5 `62c22fa9…cef6` (`kuyruk/tur2.beklenti.json`) |
| Kalibrasyon önselleri | Val aşamasındakilerle AYNI: LLM kalibre = U0[:100] (`RandomState(1234).permutation(2000)` blok 0'ın ilk 100'ü). H01 = U_k, k=0..4, 400'lük bloklar. Etiketsiz `unlabeled_2000`, U∩test = 0 (data_manifest) |
| Beklenti | `kuyruk/k5-test.beklenti.json` (bantlar `varyantlar/K5_test/beklenti_bantlari.json`, kaynak yalnız val koşumları) |

## 2. Kapsam ve koşumlar (kuyruk `k5-test`, 36 satır)

| Aşama | Satır | İçerik | Test etiketi |
|---|---|---|---|
| 1 duman | 5 | SF s0 sst2 · H03 s0 sst2 (tam eğitim + tam val + 20 test metni) · LLM v1 (val 8/set, test metni 8/set) · H01 k0 · v2 (4/4, AG alt1000 yolu) | **okunmaz** |
| 2 ön-uçuş | 11 | SF s0, s1 ve H03 s0, s1 (cr+trec, test metni 100/set) · LLM v1 (val 50/set, test metni 25/set) · H01 k0, k1 · v3, v5, v4, v2 (val 12/set, test metni 25/set) | **okunmaz** |
| 3 tam | 20 | aşağıdaki tablo | **yalnız burada, bir kez** |

| Sıra | Varyant | Seed | İçerik | Tahmini süre |
|---|---|---|---|---|
| 1 | `baseline_setfit-test` | 0–4 | `scripts/rakip_kos.py` ile aynı konfigürasyon (kod değişmeden çağrılır). Yeniden eğitim, val yeniden-üretimi (aşama-3 `baseline_setfit` preds ile), 4 set tam test, ckpt `%LOCALAPPDATA%\dz\1-9\ckpt\baseline_setfit-test\s<k>\<set>` | 5 × ≈41 dk = 3.4 sa |
| 2 | `H03_sifir_etiket_pl8-test` | 0–4 | `hibrit_kos.py --mod sifir_etiket`. P_k dosyaları sabit (sha doğrulanır). Val yeniden-üretimi tur1 aşama-3 H03 ile | 5 × ≈34 dk = 2.9 sa |
| 3 | `baseline_llm0-test` | 0 | v1, 4 set tam test, ham + kalibre (U0[:100]). Ham log-prob önbelleği `onbellek/llm0_test`. Val yeniden-üretimi 100/set (önbellek `llm0` ile) | ≈5.6 sa |
| 4 | `H01_llm_kalib_u400-test` | 0–4 | Son-işlem (`onbellek/llm0_test` − U_k önseli); val yeniden-üretimi tur1 H01 preds ile | <1 dk |
| 5–8 | `H05_prompt_v3-test`, `v5`, `v4`, `v2` | 0 | SST-2/CR/TREC tam + AG alt1000, ham + kalibre (U0[:100]). Önbellek `onbellek/llm0_p{k}_test`. Val yeniden-üretimi 50/set. v1 bu alt kümede tam testten okunur | 1.3 / 1.5 / 1.8 / 4.7 sa |

**Süre:** aşama 1 ≈0.25 sa, aşama 2 ≈1.2 sa, aşama 3 ≈21.1 sa, **toplam ≈22.5 CPU-sa**. Bütçe 18.9 + 22.5 ≈ 41.4/40, yani ≈1.4 sa aşım.
Kayda geçer (şef kararı: kapsam daraltılmaz). v2 bilinçli olarak en sona kondu, bütçe biterse kesilebilecek satır odur.
**v2 kesilirse P4, v1/v3/v4/v5 üzerinden raporlanır ve bu durum beyan edilir.**
H02 ve H04 (ÖLDÜR) teste girmez. Qwen2.5-3B de yok.

## 3. Test etiketi disiplini

1. Aşama 1–2 `--test-etiket 0` ile koşar. Tahminler yalnız etiketsiz `test_metin.jsonl` üzerinden üretilir ve `test.jsonl` hiç açılmaz.
   Audit hook sayacı `denetim_etiketli_testjsonl_erisim = 0` ve `k5_etiket_okundu = 0` bu iki aşamanın kapı kuralıdır.
   Aşama 1–2'de hiçbir test doğruluğu hesaplanmaz. Sınanan şeyler: val yeniden-üretimi, sonlu olasılıklar, etiketsiz tahmin dağılımı
   (tek-etiket yığılması) ve ckpt kaydet/yükle eşitliği.
2. Test etiketini okuyan ilk ve tek koşumlar aşama-3 satırlarıdır (`--test-etiket 1`, yalnız `-test` sonekli varyant, limitsiz).
   Onlarda da `test.jsonl` ancak bütün tahminler diske yazıldıktan sonra açılır (`denetim_etiketli_testjsonl_erisim_tahmin_sonu = 0`).
3. Etiket yolunun kodu, test dosyası açılmadan doğrulandı. Bunun için **val dosyaları test yerine** konarak (scratch koşucu) SF, LLM v1/v3
   ve H01 için `--test-etiket 1` yolu koşturuldu. Anahtarlar, alt1000 yolu ve ortalamalar çalıştı, `test.jsonl` erişimi 0 kaldı.
4. Sonuç ne olursa olsun yazılır. Teste bakıp yeniden ayar ya da yeniden seçim yapılmaz (dongu-pipeline K5.2). Aşama-3 bant ihlali
   **İNCELE** anlamına gelir (sızıntı/protokol teşhisi). Sayı yine raporlanır.

## 4. Metrikler (her aşama-3 `metrics.json`)

- `test_acc_<set>`, `test_f1macro_<set>`, `test_acc_ort`, `test_f1macro_ort`; `test_acc_agnews_alt1000`, `test_acc_ort_alt1000`
  (SST-2/CR/TREC tam + AG alt1000, şablonlar arası karşılaştırma ölçeği). LLM'de `kal_test_*` (U0[:100]). H01'de `test_*` kalibre
  (U_k), `test_ham_*` ham. v2–v5'te `test_acc_ort` = alt1000 tanımı (`test_acc_ort_tanim` alanında yazılı).
- Ek alanlar: çoğunluk oranı, entropi, TV, ECE-10. Val yeniden-üretimi için `valrep_uyum_<set>`, `valrep_uyum_min`,
  `valrep_tekrarlanamadi` (SF/H03 < 0.99, LLM/H01 < 1.0), `valrep_maxdp` ve `valrep_maxdlogp`. Ayrıca `val_test_dusus_ort`.
- `preds_test_<set>.jsonl`: `test_index`, metin, `gold`, `pred`, olasılıklar (`skorlar`, LLM'de `skorlar_kal` + `logp`). K5 sonrası
  bootstrap ve McNemar bu dosyalardan hesaplanır.

## 5. Ön-kayıtlı karşılaştırmalar

Ölçek: `test_acc_ort` (4 setin makro ortalaması), puan cinsinden Δ. Set başı Δ'lar da raporlanır.
**SF-8** = `baseline_setfit-test`, 5 seed. Örnek başı doğruluk 5 seedin ortalamasıdır, seed std ayrıca verilir.

| # | Karşılaştırma | Ölçek | Birincil çıkarım |
|---|---|---|---|
| **P1** | SF-8 − LLM v1 **ham** (`baseline_llm0-test`) | 4 set tam (AG 7600) | bootstrap %95 GA; McNemar seed başı (5 p) |
| **P2** | SF-8 − H01 **kalibre** (U400, 5 alt küme; örnek başı doğruluk 5 alt kümenin ortalaması) | 4 set tam | bootstrap GA; McNemar seed k ↔ alt küme k (H04'teki eşleme) |
| **P3a** | H03 (5 seed) − öğretmen LLM v1 ham | 4 set tam | bootstrap GA; McNemar seed başı |
| **P3b** | H03 − SF-8 (seed k ↔ seed k) | 4 set tam | bootstrap GA; eşli McNemar seed başı |
| **P4** | Şablon dağılımı: v1..v5 her biri için SF-8 − LLM (ham ve kalibre U0[:100]) | `*_ort_alt1000` (SF ve v1 aynı alt kümede okunur) | Şablon başına bootstrap GA. Özet: medyan, min, max. **v5 yalnız "oracle-şablon (val etiketiyle seçilmiş üst referans; 0-etiket önermesi dışı)" etiketiyle verilir, ana sayı olmaz.** Duyarlılık özeti v1–v4 (oracle hariç) ayrıca verilir |

- **İstatistik:** örnek-yeniden-örnekleme bootstrap, B = 10 000, seed 20261019, set içinde tabakalı. Her yeniden örneklemde Δ_ort = set
  Δ'larının makro ortalaması, yüzdelik GA. SF/H03/H01 tarafında örnek başı 5-seed (alt küme) ortalama doğruluk kullanılır. LLM deterministik.
  McNemar: her seed için 4 set birleşik 2×2 (n = 10 674; P4'te 4074). Uyumsuz çift < 25 ise kesin binom, değilse süreklilik düzeltmeli χ².
  5 p-değeri ve anlamlı seed sayısı raporlanır.
- **Karar okuması:** birincil aile P1–P4 (P3 iki parçalı). Holm düzeltmesi, α = 0.05, iki yönlü. "Anlamlı" = GA 0'ı dışlar **ve** Holm-p < 0.05.
  P4 için tahlil-tur2 §1'deki sınıf tanımları testte aynen uygulanır (SAĞLAM / SET-DUYARLI / DUYARLI, kalibre).
- **İkincil (raporlanır, karar değil):**
  (S1) her satır için val→test düşüşü (`val − test`, set başı ve ort) ve K5 bandı içinde olup olmadığı.
  (S2) H01 alt kümeleri arası test std'si.
  (S3) TREC açığı: TREC'te SF − LLM (5 şablon, kalibre) her şablonda > 0 mı? Val'de 5/5 idi (tahlil-tur2 §3c).
  (S4) **Keşifsel, ön-kayıtlı:** seçimsiz şablon topluluğu. 5 şablonun kalibre log-olasılıklarının ortalaması, `*_alt1000` ölçeğinde,
  önbelleklerden 0 CPU ile hesaplanır. Val'de hesaplanmadı (tahlil-tur2 §3b-4). Karar kuralına girmez.
  (S5) literatür çıpası: SF-8 CR ve AG test değerleri ile Tunstall 2022 (CR 88.5±1.9, AG 82.9±2.8) karşılaştırması.

## 6. Beklenti (özet; ayrıntı `kuyruk/k5-test.beklenti.json`)

- Val yeniden-üretimi: SF/H03 `valrep_uyum_min` ≥ 0.99 (ölçülmüş determinizm 1.0). LLM ve H01 = 1.0, |Δlogp| ≤ 1e-3. ckpt yeniden
  yükleme |Δp| ≤ 1e-6.
- Test bantları (İNCELE): merkez = kolun val değeri, yarı genişlik 3·sqrt(σ_seed²(1+1/n) + c(1−c)/n_val + c(1−c)/n_test). Alt sınır şans,
  üst sınır KIRMIZI tam-FT tavanı (SST-2 0.950, CR 0.924, TREC 0.974, AG 0.938; tur 1–2 ile aynı). Örnek: SF `test_acc_ort` ∈
  [0.781, 0.907], LLM v1 ham [0.661, 0.737], H03 [0.758, 0.862], H01 [0.756, 0.829], v5 ham (alt1000) [0.802, 0.868].
- Tek-etiket yığılması: çoğunluk oranı ≤ 0.95 (tur 2 ile aynı).

## 7. Sapma

- (2026-10-19, başlatmadan önce) Beklenti dosyası kuyruk kurulduktan sonra, başlatmadan önce iki kez düzeltildi. (i) aşama-3
  `min_kosum` 24 → 20 (gerçek satır sayısı). (ii) `kollar_farkli` kuralı kaldırıldı, gerekçe dosyadaki `_kollar_farkli_notu`.
  Hiçbir koşum başlamamıştı, hiçbir test değeri görülmemişti.
