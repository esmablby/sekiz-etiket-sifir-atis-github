# Rakip Kurulumu — K3 (iki taraflı baseline: SetFit 8-shot ve sıfır-atış Qwen2.5-1.5B)

*rakip-kurucu · 2026-10-18 · donanım: Intel i7-1165G7 (4C/8T), GPU yok, 32 GB RAM, Windows 11*
Çıpa: `notlar/literatur-cipa.md` (K1.5). Ortam: `env/KURULUM.md` (venv `%LOCALAPPDATA%\dz\1-9\.venv`).

## 1. Resmî kod ve sürümler (R1)
| Bileşen | Sürüm / pin | Kaynak |
|---|---|---|
| SetFit (rakip A) | `setfit==1.2.0` pip paketi = **huggingface/setfit tag v1.2.0, commit `6cb5556359ca558c6321e34986cf0b37320042af`** | https://api.github.com/repos/huggingface/setfit/git/ref/tags/v1.2.0 |
| SetFit gövdesi | `sentence-transformers/paraphrase-mpnet-base-v2` @ `6cc9279c672dc57f94445ef259b28a1b736fec8f` (kodda sabit) | HF |
| LLM (rakip B) | `Qwen/Qwen2.5-1.5B-Instruct` @ `989aa7980e4cf806f80c7fef2b1adb7bc71aa306` (kodda sabit) | HF, apache-2.0 |
| Çerçeve | torch 2.14.1+cpu · transformers 5.20.1 · sentence-transformers 6.1.0 · datasets 5.1.0 · scikit-learn 1.9.1 | `env/requirements.lock` (yeni paket eklenmedi) |

Rakip kodu pip paketi olarak kurulu (`site-packages/setfit`), **değiştirilmedi** (R2) → `rakip/YAMALAR.md` gerekmedi.
Köprüler dışarıda: `scripts/rakip_kos.py` (SetFit), `scripts/llm_zeroshot.py` (LLM), ortak yardımcılar `scripts/ortak.py`,
sabit prompt `scripts/prompts/prompt_v1.json` (sha256 `f957129e6505…`, tam değer her LLM `metrics.json`'da `prompt_sha256`).
Betikler HF_HOME / HF_HUB_OFFLINE=1 varsayılanlarını kendileri koyar (kuyruk ortamı aktarmasa da model önbellekten, sabit revizyonla yüklenir).

## 2. Komutlar (kopyala-çalıştır, PowerShell)
```powershell
$env:HF_HOME="$env:LOCALAPPDATA\dz\1-9\hf_cache"; $env:PYTHONIOENCODING="utf-8"; $env:TOKENIZERS_PARALLELISM="false"; $env:HF_HUB_DISABLE_SYMLINKS_WARNING="1"
$PY="$env:LOCALAPPDATA\dz\1-9\.venv\Scripts\python.exe"
# SetFit: bir koşum = bir seed × 4 set
& $PY scripts\rakip_kos.py --seed 0 --setler sst2,cr,trec,agnews --split val --out <RUN_DIR>
# LLM sıfır-atış: tek koşum (seed etkisiz)
& $PY scripts\llm_zeroshot.py --seed 0 --setler sst2,cr,trec,agnews --split val --dtype float32 --out <RUN_DIR>
# duman: --limit 20 (yalnız değerlendirme örneği sınırlanır; SetFit eğitimi kısaltılmaz)
```
TEST KİLİDİ: `--split test` yalnız `--varyant <ad>-test` ile çalışır (iki betikte de doğrulandı: rc=1, "TEST KİLİTLİ").
Kuyruk: `kuyruk/k3-baseline.jsonl` (10 satır) · beklenti `kuyruk/k3-baseline.beklenti.json` · canlı kural `kuyruk/k3-baseline.kural.json`
(`{"nan_kes":true,"min_adim":0,"alt_sinir":{"val_sans_ustu":0.0},"sabit_sn":900}` — progress.json'a set bitince
`val_sans_ustu = acc − şans` yazılır; şansın altı → öldür). Kural dosya yolu ile verildi (PowerShell 5.1 yerel komutlara JSON tırnağını bozuyor).

## 3. Protokol eşleme — SetFit (R3)
| Ayar | Makale (Tunstall 2022 §3.1, §4.4) | Resmî betik `scripts/setfit/run_fewshot.py` | Biz (setfit 1.2.0) | Not |
|---|---|---|---|---|
| Gövde | paraphrase-mpnet-base-v2 | aynı | aynı, rev sabit | — |
| Kayıp | CosineSimilarityLoss | aynı | aynı (1.2.0 varsayılanı) | — |
| Çift sayısı R | 20 | `--num_iterations 20` | `num_iterations=20` **açık** | 1.2.0'da num_iterations verilince `sampling_strategy` devre dışı; çift = 20·N poz + 20·N neg (sst2/cr 640, agnews 1280, trec 1920) |
| Epoch (gövde) | 1 | 1 | `num_epochs=1` | 1.2.0'da `num_epochs=(1,16)`; ikinci değer yalnız diferansiyellenebilir başlık için, LogReg'de kullanılmaz |
| Batch | 16 | 16 | `batch_size=16` | — |
| Gövde lr | **1e-3 (metin)** | `--lr 1e-3` trainer'a **geçirilmiyor** → SetFitTrainer varsayılanı **2e-5** | `body_learning_rate=2e-5` | **SAPMA (metinden), koda uyum.** Çıpa §0.2: fiilen kullanılan değer 2e-5; Pauli 2023 reprodüksiyonu da betik uygulamasını kullandı. Etkisi: literatür sayıları zaten 2e-5 ile üretildiğinden replikasyona etkisi beklenmez |
| Warmup | (belirtilmemiş) | v0.1 trainer: %10 | `warmup_proportion=0.1` (1.2.0 varsayılanı) | — |
| Maks. uzunluk | 256 | 256 | `max_length=256` **açık** + `model_body.max_seq_length=256` | 1.2.0 varsayılanı None (gövdenin 512'si) olurdu |
| Başlık | LogisticRegression | aynı | `SetFitModel` varsayılan sklearn `LogisticRegression()` | — |
| Doğrulama / erken durdurma | yok | yok | `eval_strategy="no"`, `save_strategy="no"` | gerçek az-örnekli koşul (Perez 2021) |
| Eğitim örneklemi | 10 rastgele bölme (`create_samples`, sınıf başına `sample(8, random_state=seed)`) | aynı | **bizim `data/<set>/fewshot_8_seed{0..4}.jsonl`** (5 bölme) | **SAPMA:** (a) 5 bölme (konu kartı bütçesi) vs 10; (b) örneklem algoritması setfit `sample_dataset` mantığı (karıştır→sınıf başına ilk 8), `create_samples` değil → makalenin bölmeleriyle birebir aynı DEĞİL. Gerekçe: tüm kollar (SetFit, hibrit, varyantlar) aynı dosyaları okumalı (şef kararı). Etki: bölme varyansı aynı dağılımdan; ortalama beklentisi değişmez, 5 bölmede SE ≈ std/√5 |
| Eğitim seed'i | (belirtilmemiş; v0.1 varsayılanı 42) | — | `seed=k` (TrainingArguments) + `random/np/torch` = k | seed bölmeyle bağlı (R5) |
| Çift üretimi | v0.x `sentence_pairs_generation` (rastgele) | — | 1.2.0 `ContrastiveDataset` (sabit `RandomState(42)` ile kombinasyon karıştırma) | **SAPMA (sürüm):** çift sırası/seçimi v0.x'ten farklı; çift sayısı aynı. Pauli 2023 de güncel kodla yakın değer bulmuş (CR +1.1, AG −0.1) |
| Değerlendirme kümesi | resmî TEST (CR 753, AG 7600) | aynı | **VAL** (train havuzundan tabakalı, seed 1234; CR 301, AG 500) | **SAPMA (sözleşme M4):** test kilitli. Val aynı kaynak dağılımdan; tek-seed bandı literatür ±2·std, ortalama kapısı çıpa §1.5. Val küçük → ek gürültü (CR n=301: SE≈1.8 puan; AG n=500: SE≈1.7) |
| TREC | 50 ince sınıf, yalnız dev | — | 6 kaba sınıf (`label_coarse`), 48 örnek | çıpa yok (çıpa §0.3) |
| SST-2 | yalnız dev | — | test 1821 kilitli, val 500 | çıpa yok |
| Donanım | p3.2xlarge V100, ~30 sn/bölme | — | CPU 4 thread | süre farkı yalnız maliyet ekseni; sonuç etkilenmez |

Rakibi zayıflatabilecek bir ayar yok: epoch/çift sayısı kısaltılmadı, lr makale-kodu ile aynı, başlık aynı.

## 4. Protokol — sıfır-atış LLM (baseline_llm0)
| Ayar | Değer | Gerekçe |
|---|---|---|
| Model | Qwen2.5-1.5B-Instruct, rev sabit, **float32** | Ölçüm: bf16 CPU'da ~3× yavaş (sst2 3958 vs 1292 ms/örnek; cr 4482 vs 1538) — i7-1165G7'de yerel bf16 yok; doğruluk iki dtype'ta aynıydı (sst2 0.75, cr 1.00, ilk 20; bf16 ölçümü cr sonrası durduruldu) |
| Prompt | `prompt_v1.json`, sohbet şablonu (system + user), sabit; sürüm/sha256 metrics'te | ön-kayıt (çıpa §2.3); duyarlılık ayrı kol |
| Etiket sözcükleri | sst2/cr: negative/positive · trec: description/entity/abbreviation/human/number/location · agnews: World/Sports/Business/**Technology** | Zhao 2021 / Min 2022 standartları; AG'de "Sci/Tech" 3 jeton (`Sci`,`/T`,`ech`) olduğundan "Technology" seçildi → **tüm etiketler tek jeton** |
| Puanlama | asistan önekinden sonra etiket jetonunun log-olasılığı (tam sözlükte log_softmax), argmax; skor = etiket kümesinde yeniden normalize olasılık | Etiketler tek jeton olduğundan ilk-jeton puanı = TAM etiket dizisi log-olasılığı (toplam = ortalama; yaklaşım yok). Kapalı küme → ayrıştırma hatası yok. Greedy çözmenin etiket kümesine kısıtlanmış hâli. Çok jetonlu etiket gelirse kod toplam log-olasılığa düşer (çıpa §2.3) |
| Belirlenimcilik | `torch.inference_mode`, örnekleme yok; uzunluğa göre sıralı, sola dolgulu toplu iş (batch 8) + açık `position_ids` | Duman: aynı 20 örnek iki kez → aynı tahmin, max|Δlogp| = 0.0; farklı toplu-iş bileşimine karşı da 0.0 |
| Seed | etkisiz (eğitim yok) → **R5 bilinçli istisnası**: tek koşum (seed 0) + determinizm kontrolü (`determinizm_ayni_tahmin`) | beklenti.json `_r5_istisnasi` |
| Ek metrikler | `val_cogunluk_orani_<set>`, `val_tahmin_entropi_<set>` (normalize), `val_etiket_kutlesi_<set>` (etiket kümesine düşen olasılık kütlesi = yönerge uyumu), `ort_prompt_jeton_<set>` | etiket yanlılığı (Zhao 2021), çıpa §2.2b |
| Sınırlılık | Qwen2.5 eğitim verisi bilinmiyor → kirlenme olası (çıpa §2.3-4) | makalede tehdit olarak |

## 5. metrics.json (iki kol ortak; düz sözlük, iç içe yalnız `alt_grup`)
`val_acc_<set>`, `val_f1macro_<set>`, **`val_acc_ort` (ANA METRİK, 4 set ortalaması)**, `val_f1macro_ort`, `egitim_sure_sn`
(SetFit: 4 set gövde+başlık eğitimi toplamı; LLM: 0.0), `egitim_sure_sn_<set>` (SetFit), `cikarim_sure_sn`, `ornek_basina_ms_<set>`,
`param_sayisi` (SetFit gövde 109,486,464; Qwen 1,543,714,304), `cihaz` = "cpu / i7-1165G7", `alt_grup` (`<set>_<etiketadı>` sınıf doğruluğu),
`val_cogunluk_orani_<set>`, `val_tahmin_entropi_<set>`, `n_val_<set>`, SetFit: `setfit_val_acc_<set>` (kola özgü beklenti anahtarı), `n_egitim_cift_<set>`;
LLM: `determinizm_*`, `val_etiket_kutlesi_<set>`, `model_yukleme_sn`, `prompt_sha256`, `dtype`, `puanlama`. Test metriği yazılmaz.
Tahminler: `{RUN_DIR}/preds_<set>.jsonl` → `text, gold, gold_ad, pred, pred_ad, skorlar` (sınıf olasılıkları) — K3.5 hata analizi için.

## 6. Duman ölçümleri (2026-10-18, foreground, seed 0, set başına ilk 20 val örneği; SetFit eğitimi TAM)
| Set | SetFit eğitim (s) | adım (çift/16) | SetFit çıkarım ms/örnek | LLM fp32 ms/örnek | LLM bf16 ms/örnek | SetFit val_acc (n=20) | LLM val_acc (n=20) |
|---|---|---|---|---|---|---|---|
| sst2 | 210.0 | 40 | 47.2 | 1292 | 3958 | 0.85 | 0.75 |
| cr | 243.4 | 40 | 62.2 | 1538 | 4482 | 1.00 | 1.00 |
| trec | 357.2 | 120 | 22.7 | 2087 | — | 0.90 | 0.85 |
| agnews | 842.9 | 80 | 132.3 | 2143 | — | 0.90 | 0.55 |
n=20 doğrulukları yalnız kod yolu kanıtıdır (yorumlanmaz). SetFit seed 0 dört set toplam eğitim ≈ 1654 s (27.6 dk);
AG News adımı ≈10.5 s (uzun metin), diğerleri 3–6 s. LLM ort. prompt uzunluğu 102/112/164/151 jeton; model yükleme 3.7 s.
LLM etiket kütlesi: sst2 1.000, cr 1.000, trec 0.886, agnews 0.995 (model talimata uyuyor).

## 7. Tam koşum süre tahmini (aşama → kuyruk satırları)
| Aşama | Satır | Tahmini süre |
|---|---|---|
| 1 duman | SetFit s0 sst2×20 val · LLM 4 set×20 val | ~4 dk + ~3.5 dk ≈ **8 dk** |
| 2 ön-uçuş | SetFit s0 4 set tam val (1801 örnek) · LLM 4 set×100 val | ~30 dk + ~12 dk ≈ **42 dk** |
| 3 tam | SetFit s0–s4 (5 × ~30 dk) · LLM 4 set tam val (1801 örnek × ~1.8 s) | 150 dk + ~55 dk ≈ **3.4 sa** |
| **Toplam** | 10 koşum, `--paralel 1` (CPU paylaşımı süre ölçümünü bozar) | **≈ 4.3 saat** |
Zaman sınırları: SetFit 60 dk/koşum, LLM tam 100 dk, LLM ön-uçuş 30 dk, duman 15 dk. Dizüstü şarjda, uyku kapalı olmalı.

## 8. Replikasyon kapısı önerisi (şef koşturur; çıpa §1.5)
Ana metrik dört setin ortalaması olsa da literatür çıpası yalnız CR ve AG News için var; kapı set bazlı metrikle koşulur:
```
python SK/replikasyon_kapisi.py --kok WS --baseline baseline_setfit --metrik val_acc_cr --yon max --lit 0.885 --lit-ust 0.896 --tolerans 0.017 --kaynak "Tunstall 2022 Tablo 2 (88.5±1.9) / Pauli 2023 Tablo 2 (89.6±1.5); biz VAL (n=301), lit. TEST"
python SK/replikasyon_kapisi.py --kok WS --baseline baseline_setfit --metrik val_acc_agnews --yon max --lit 0.828 --lit-ust 0.829 --tolerans 0.025 --kaynak "Tunstall 2022 Tablo 2 (82.9±2.8) / Pauli 2023 Tablo 2 (82.8±2.4); biz VAL (n=500), lit. TEST"
```
SST-2, TREC (6 sınıf) ve LLM kolu: çıpasız → yalnız beklenti dosyasındaki sağlık bantları (çoğunluk+0.05 alt, tam ince ayar tavanı üst, yığılma <0.9).
