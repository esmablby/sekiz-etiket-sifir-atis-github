# Deney Günlüğü — 1.9 · SetFit (8 örnek) vs Sıfır-Atış LLM

Bu günlük makalenin iki bölümünü doğrudan besler: **"Deney kaydı / orkestrasyon günlüğü"**
(kaç varyant, hangi komutlarla) ve **"Başarısız denemelerin analizi"** (yz5 raporu §9 — notlandırma
maddesi 5). Her tur bir satırdır; silinmez, üstü çizilmez. Metrik: val_acc_ort (4 setin ortalaması, validation; test kilitli).

## Tur tablosu

| Tur | Tarih | Hipotez | Ebeveyn → Varyant | Koşum id'leri | Ana metrik (ort±std, n) | Δ vs ebeveyn | Karar | Öğrenilen |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-10-18 | — (replikasyon) | — → baseline_setfit | k3-baseline-v2 aşama 3 (5 seed) | 0.8436 ± 0.0166 (n=5) | — | YEŞİL (CR, AG literatür aralığında) | SF seed varyansı tahmin kaymasından |
| 0 | 2026-10-18 | — (rakip B) | — → baseline_llm0 | 20261018-052349_baseline_llm0_s0 | 0.6988 (deterministik, n=1 istisna) | — | sağlık geçti | AG'de World'e yığılma (0.612) |
| 1 | 2026-10-18 | ALT-1 | llm0 → alt1_onbellek | 20261018-073755_alt1_onbellek_s0 | 0.6988 | uyum 1.0000 | altyapı GEÇTİ | ham log-prob önbelleği, 5.04 CPU-sa |
| 1 | 2026-10-18 | H01 | baseline_llm0 → H01_llm_kalib_u400 | 20261018-135915…s0 – 135917…s4 | 0.7920 ± 0.0032 (n=5 alt küme) | +9.32 (AG +28.3, TREC −0.9) | İNCELE (teşhisli, TUT değil) | Negatif kontrol başarısız (+21.4): önsel etiket-jetonuna özgü, alana değil |
| 1 | 2026-10-18 | H02 | baseline_setfit → H02_hibrit_pl8 | 20261018-135918…s0 – 170318…s4 | 0.8468 ± 0.0067 (n=5) | +0.33 (p=0.614) | ÖLDÜR | 8 sahte etiket eklemek SF'yi geçmiyor; varyans azalması zayıf (F p=0.052) |
| 2 | 2026-10-18 | H04 | baseline_setfit → H04_router_q10 | 20261018-200330_H04_router_q10_s0 – 200332…s4 (tur2-h04-v2 aşama 3) | 0.8464 ± 0.0176 (n=5) | +0.29 (p=0.408; 2/5 > 0) | ÖLDÜR | Oracle tavanı +7.37 ama yakalanan +0.29; devir isabeti .43–.64 → darboğaz seçici. Keşifsel: LLM bileşeninin şablonuna göre Δ −0.04…+0.68 |
| 2 | 2026-10-18/19 | H05 (rapor) | baseline_llm0 (v1) → H05_prompt_v2…v5 | 20261018-213451_v2, 20261019-001413_v3, 20261019-005627_v4, 20261019-015540_v5 (tur2-v2 aşama 3) | ham ort .699–.835 (max−min 13.6); kal .778–.833 (std 4.80→1.89); 5 şablon, deterministik | Δ yok (rapor) | SET-DUYARLI | v1 ham en kötü şablon. AG World yığılması formata bağlı. SF'nin TREC üstünlüğü 5/5 şablonda. v5 = oracle-şablon, seçilmez |
| 1 | 2026-10-18 | H03 | baseline_setfit (ref. llm0) → H03_sifir_etiket_pl8 | 20261018-174818…s0 – 191154…s4 | 0.8098 ± 0.0121 (n=5) | öğretmene +11.09; SF'ye −3.38 (p=0.039) | TUT (öğretmen ekseni) | AG kazancının ≈%95'i eğitimsiz önsel silmeyle de alınıyor; TREC'te öğretmen hatası anlamsal |

## Arıza / beklenti ihlali kayıtları
| Tarih | Belirti | Hipotez | Teşhis yöntemi | Kök neden | Düzeltme | Etkilenen koşumlar (geçersiz sayılan) |
|---|---|---|---|---|---|---|
| 2026-10-18 02:30 | LLM CR val 0.98, tek sınıf 0.98 (aşama 2) | K3 | beklenti kapısı + veri sırası denetimi | `--limit` ilk-N; CR val etikete sıralı | sınıf-tabakalı limit; k3-baseline-v2 duman'dan | k3-baseline aşama 1–2 (yalnız duman/ön-uçuş) |
| 2026-10-18 06:17 | leaderboard'da seed 0 üç kez | K3 | koşum sayımı | skill betikleri aşama 1/2'yi sayıyordu | asama filtresi | yok (yeniden üretildi) |
| 2026-10-18 19:35 | H02 erken-öldürme elle denetlenmedi | H02 | sonradan seed-eşli Δ | ara olay için uyanma kanalı yok | sonradan denetlendi: tetiklenmezdi | yok |
| 2026-10-18 20:12 | H05 v3 TREC etiket kütlesi 0.145 (duman; tam val'de SST-2 .315, CR .492, TREC .069, AG .082) | H05 G2 | ilk-jeton dağılımı tanısı | v3'te sistem mesajı/kapanış yok → model "The…" ile başlıyor (şablon özelliği) | yok (kart: raporda kalır) | yok |
| 2026-10-18 20:09 | v2 örnek başına 2.8× yavaş | H05 bütçe | ms/örnek ölçümü | çok-jetonlu etiket yedek yolu toplu değil | yok; tur 2 ≈ +1.2 sa aşım | yok |
| 2026-10-18 ~20:02 | tur2-h04 iki denetim koşumu rc=96 (yetim damga) | H04 | süreç denetimi | PowerShell `Select -First` boru hattını kesti | tur2-h04-v2 dumandan | 2 denetim koşumu (aşama 1) |
| 2026-10-18 21:34 | tur2 aşama-2 İHLAL: v5 kal AG 47/50 = 0.94 > 0.938 | H05 | sızıntı denetimi + Wilson GA [0.84, 0.98] | n=50 örneklem gürültüsü; arıza yok | eşik değişmedi; tur2-v2 = yalnız aşama 3 (deterministik). Tam val: 0.900 < 0.938, kapı GEÇTİ | yok |
| 2026-10-19 04:47 | k5-test aşama-2 İHLAL: ckpt_yeniden_yukleme_maxdp 1.43e-6 / 1.19e-6 > 1e-6 (TREC) | K5 | geri yüklenen ckpt ile 100 test metni yeniden tahmin (argmax uyumu 1.0) + değerlerin 2^-23 katı olduğu | float32 yuvarlama; ön-kayıtlı eşik tek duman ölçümünden (0.0), tolerans yok | eşik kaynağıyla 1e-5 (kanca kuralıyla aynı); kod değişmedi; k5-test-v2 = yalnız aşama 3 | yok (test etiketi okunmadı) |
| 2026-10-18 20:00 | leaderboard p'leri normal yaklaşımla | tur 1 | tahlilci kesin p ile karşılaştırma | leaderboard sistem Python'uyla (scipy yok) koşturuldu | venv Python'uyla yeniden üretildi (H03 p 0.0526→0.0388) | yok |

## Bütçe sayacı (K4'ten itibaren; üst sınır 8 tur / 40 CPU-sa)
- Tur 1: ALT-1 5.62 sa (kuyruk duvar saati 20243 s) + tur1 6.86 sa (24695 s) = **12.48 CPU-sa**
- Tur 2: tur2-fg duman ≈0.1 + tur2 (aşama 1–2) ≈1.2 + tur2-v2 5.13 (18453 s) + H04 ≈0 ≈ **6.4 CPU-sa** (tahmin 5.3; v2 çok-jetonlu yol)
- Toplam: **≈18.9 / 40 CPU-sa** · Tur: 2 / 8
- **K4 kapandı (2026-10-19, şef):** bütçe çıkışı. K5 testi bütçeye dahil sayıldı (≈21 sa planı → ≈39.8/40). LLM kolu sayacı **1/2** olarak beyan edilir (2/2 değil).
- Durma kuralı (kol bazında, ardışık 2 tur Δ<0.5): SF/hibrit kolu 1/2 (H02 ölü); LLM kolu 0/2 (H01 +9.3 ölçüldü, TUT değil — muhafazakâr okuma 1/2'ye karşı şef kararı: ölçülen Δ sayılır, 0/2).
- **K5 testi (2026-10-19…23):** 20 geçerli aşama-3 koşumu (k5-test-v2 5 + v3 11 + v4 3 + v5 1) = 17.69 CPU-sa; tüm K5 damgaları (duman/ön-uçuş 1.29 + yarım/yetim/kesik 2.42 dahil) 21.41 CPU-sa → K4+K5 toplamı **≈40.34 CPU-sa** (damgasız yarımlar hariç; plan tahmini 41.4). Proje toplamı K3 dahil 44.95 (`sonuclar/butce-tablosu.md`; etiket düzeltmesi 2026-10-23). Birleşik aşama-3 kapısı İHLAL→İNCELE (TREC val→test yukarı kayması, arıza yok). P1 +11.49 ✔, P2 +0.07 ✘, P3a +9.09 ✔, P3b −2.40 ✔(seed-düzeyi ✘), P4 ham 4/4 ✔ kal 0/4. **K5 çıkış B** (karar.md).

| Tarih | Olay | Faz | Teşhis yolu | Kök neden | Çözüm | Kayıp |
|---|---|---|---|---|---|---|
| 2026-10-23 03:24 | k5-test birleşik aşama-3 İHLAL: 19/20 TREC testinde yukarı, 1 AG H03 s4 −0.002 | K5 | valrep 1.0, etiket erişimi 0, gold özdeş, preds↔metrics 120/120; TREC sınıf karışımı TV 0.140 | val→test dağılım kayması (TREC val train'den bölündü); bant modeli kaymayı kapsamıyor | Plan §3.4: İNCELE, sonuç raporlanır, yeniden koşum yok; makalede bulgu (S1/S3) | yok |
