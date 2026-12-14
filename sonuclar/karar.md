# K5 karar taslağı — 1.9 · "8 etiket mi, sıfır mı?" (deney-tahlilci, mod 3)

*2026-10-23. Bu bir **taslaktır**. Karar şefindir (devredilmiş yetki, `orkestrasyon_durumu.md` YETKİ). Bütün sayılar betik çıktısından alındı:
`varyantlar/K5_test/k5_analiz.py` → `sonuclar/k5-test-sonuc.md` / `.json`, `sonuclar/ablasyon.csv`; leaderboard'lar `leaderboard.py` ile
(`sonuclar/leaderboard-test*.md/csv`, `leaderboard-val-k5.md/csv`). Test kilidi bir kez açıldı (k5-test-v2…v5, 20 geçerli koşum).
Teste bakıldıktan sonra yeniden ayar, seçim ya da koşum YAPILMADI. Plan dışı her analiz `k5-test-sonuc.md` §5'te "Sapma" olarak beyan edildi.*

**Önerilen çıkış: B — GEÇEMEDİ, ANLAŞILDI (analiz / "ne zaman hangisi" makalesi).** Gerekçe §3.

> **ŞEF KARARI (2026-10-23 03:55, devredilmiş yetki — orkestrasyon_durumu.md YETKİ): ÇIKIŞ B SEÇİLDİ.**
> Şef denetimi: leaderboard-test.md ile P1 (+11.49), P2 (SF−H01 +0.07; leaderboard'da H01−SF −0.07), P3b (−2.40, seed-eşli p=0.117) bağımsız olarak tutuyor.
> A reddedildi: tek TUT ucu (H03) 0-etiketli kalibre LLM'in −2.33 gerisinde. C reddedildi: replikasyon YEŞİL, test çıpası tutuyor.
> Makale yükümlülükleri: P3b iki hükümle birlikte yazılır (ön-kayıtlı örnek-bootstrap "anlamlı"; seed-düzeyi duyarlılık "anlamsız");
> P2 eşitliği set düzeyinde zıt etkilerin toplamı olarak sunulur (AG −2.8, CR +2.4); v5 ve S4 topluluğu ana sayı/başlık iddiası olmaz.

---

## 1. Test istatistiği (D2)

### 1a. Kollar (test, `test_acc_ort`, 4 set makro; leaderboard-test.md)

| kol | etiket | test ort | val ort | val − test |
|---|---|---|---|---|
| SF-8 (`baseline_setfit-test`, 5 seed) | 8/sınıf | 0.8311 ± 0.0227 | 0.8436 | +1.25 |
| LLM v1 ham (`baseline_llm0-test`) | 0 | 0.7163 | 0.6988 | −1.75 |
| LLM v1 kalibre U0[:100] | 0 (100 etiketsiz) | 0.8258 | 0.7902 | −3.56 |
| H01 kalibre U400_k (5 alt küme) | 0 (400 etiketsiz) | 0.8304 ± 0.0026 | 0.7920 | −3.84 |
| H03 sıfır-etiket SetFit (5 seed) | 0 | 0.8071 ± 0.0162 | 0.8098 | +0.27 |
| v5 ham / kal (alt1000 ölçeği) — **oracle-şablon** | 0 (+ val etiketiyle seçim) | 0.8731 / 0.8720 | 0.8351 / 0.8328 | −3.80 / −3.92 |
| 5-şablon kalibre topluluğu (S4, keşifsel, alt1000) | 0 | 0.8743 | hesaplanmadı | — |

### 1b. Ön-kayıtlı birincil aile (Holm, 12 hipotez; "anlamlı" = GA 0'ı dışlar ve Holm-p < 0.05)

| # | Δ (puan) [%95 GA] | Holm-p | McNemar anlamlı seed | anlamlı | iki düzeyli GA (seed+örnek, duyarlılık) |
|---|---|---|---|---|---|
| P1 SF-8 − v1 ham | **+11.49** [+10.02, +12.95] | 0.0024 | 5/5 | **EVET** | [+9.15, +13.74] EVET |
| P2 SF-8 − H01 kalibre | **+0.07** [−1.17, +1.27] | 0.91 | 3/5 (yönler karışık) | hayır | [−2.13, +2.19] hayır |
| P3a H03 − öğretmen v1 ham | **+9.09** [+7.56, +10.61] | 0.0024 | 5/5 | **EVET** | [+7.12, +11.04] EVET |
| P3b H03 − SF-8 | **−2.40** [−3.37, −1.40] | 0.0024 | 4/5 | **EVET** | [−4.83, −0.13], Holm 0.23 → **hayır** |
| P4 SF − LLM ham, v1–v4 | +5.78 … +11.68 | 0.0024 (hepsi) | 4–5/5 | **4/4 EVET** | 4/4 EVET |
| P4 SF − LLM kal, v1–v4 | −0.89 … +1.72 (medyan −0.07) | 0.079–0.79 | karışık | **0/4** | 0/4 |
| P4 v5 ham / kal (oracle, aile dışı) | −4.13 / −4.03 (LLM önde) | dahil olsa 0.0028 | 5/5 | — | [−6.43, −2.01] / [−6.32, −1.91] |

- **P4 sınıfı (testte, kart tanımları aynen):** 5 şablonla **DUYARLI** (2/5 şablonda kalibre LLM ort ≥ SF ort: v2 0.8396, v3 0.8407, v5 0.8720 > SF 0.8318).
  Oracle hariç v1–v4'te de **DUYARLI** (v2, v3). Val'de sınıf SET-DUYARLI idi; testte bir basamak kötüleşti.
- **Val→test düşüşü (aşırı-ayar işareti):** SF-8'in kendi düşüşü +1.25 puan (bant içinde). Asıl kayma LLM tarafında ve **yukarı yönde**:
  SF − H01 farkı val +5.16 → test +0.07. Bunun kaynağı TREC: H01 val 0.629 → test 0.748, SF 0.766 → 0.752. Aşırı-ayar değil, dağılım kayması (§2).
- **P3b'nin hükmü seed varyansına duyarlı:** plan bootstrap'ı seed ortalamasını yeniden örneklediği için ön-kayıtlı hüküm "anlamlı". Seed düzeyinde
  eşleştirilmiş t (n=5) p=0.117, iki düzeyli bootstrap Holm-p 0.23. Makalede iki hüküm birlikte yazılmalı.

## 2. Kırmızı bayrak taraması ve İNCELE bulgusu

| bayrak | ölçüm | okuma |
|---|---|---|
| Birleşik aşama-3 kapısı İHLAL → İNCELE | 20 ihlalin 19'u TREC testinde yukarı yönde (LLM/H01/H03/v3–v5 kalibre ve v5 ham) | Arıza değil: valrep uyum 1.0 (tüm kollar), test etiketi erişim disiplini 0, gold 20 koşumda özdeş, preds↔metrics 120 kontrol fark 0. Aynı gold'la SF TREC val→test kararlı (0.766→0.752), yani etiket eşlemesi sağlam |
| TREC kayması: mekanizma | Sınıf karışımı TV(val, test) = 0.140 (test: desc 0.276 vs 0.214, num 0.226 vs 0.160, hum 0.130 vs 0.226) | Val karışımıyla ağırlıklandırınca SF − v1 kal TREC farkı −0.2'den yalnız **+1.7**'ye, SF − H01 +0.4'ten **+2.5**'e çıkıyor (val'de +12.2 / +13.8). Açığın kapanmasının **küçük bir kısmı** sınıf karışımından geliyor, büyük kısmı sınıf içi: LLM test sorularında daha isabetli. Keşifsel teşhis (Sapma S-3) |
| Görülmemiş kadar iyi | v5 ort 0.873, topluluk 0.874; KIRMIZI tam-FT tavanları aşılmadı (TREC max 0.804 < 0.974; AG 0.884 < 0.938) | Bayrak yok. Ancak topluluk ve v5 val'de görülmemiş düzeyde (val v5 0.835) → bu da TREC kaymasının parçası (v5 TREC val 0.686 → test 0.804) |
| Literatür çıpası (S5) | SF-8 test CR 88.95 ± 1.53 (Tunstall 88.5 ± 1.9; Pauli 89.6 ± 1.5); AG 81.67 ± 4.11 (82.9 ± 2.8; 82.8 ± 2.4) | Replikasyon testte de tutuyor. AG seed std (4.11) literatürden geniş, n=5 |
| H01 negatif kontrol | val Δ_neg AG = +21.4 ≥ +20 (ablasyon.csv) | Tur 1'den İNCELE-teşhisli. H05 bulgusuyla "jeton × şablon önseli" diye daraltıldı. Testte H01 kazancı +11.42 [+10.46, +12.41] (betimsel) |
| Bit-bit aynı sonuç | yok | — |
| Alt grup çöküşü | v3 ham TREC abbr/num recall 0.00/0.06; v4 ham TREC hum 0.15 | Şablon özelliği, raporda kalır. Kalibrasyon bunu kısmen gideriyor |

Kırmızı bayrak sayısı: **3** (TREC val→test kayması; P3b'nin seed varyansına duyarlılığı; S4/v5'in val'in çok üstünde çıkması). Hiçbiri arıza değil.
Üçü de "val'de kurulan sıralama teste taşınmıyor" bulgusunun parçası.

## 3. Üç çıkış için kanıt

| | A — GEÇTİ | **B — GEÇEMEDİ, ANLAŞILDI ✔ (öneri)** | C — TEKRARLANAMADI |
|---|---|---|---|
| Kazanan | TUT zincirinin ucu yalnız H03 (öğretmen ekseni) | Manipülasyonların hiçbiri SF-8'i geçmedi. "0 etiket ↔ 8 etiket" kalibrasyonla başa baş | — |
| Lehte | P3a: H03 öğretmenini +9.09 [+7.56, +10.61] geçer (iki düzeyli de anlamlı). Kalibrasyon ham LLM'i +11.42 geçer (betimsel) | P1 anlamlı ama P2 sıfır (+0.07 [−1.17, +1.27]). P4 kalibre v1–v4'te 0/4 anlamlı (Δ −0.89…+1.72). Oracle v5 ve seçimsiz topluluk SF'yi **geçiyor** (−4.03; −4.26). Mekanizmalar ölçülü: (i) etiket-jetonu × şablon önseli (kalibrasyon kazancı v1 +11.04, v2 +9.92, v4 +8.62, v3 +6.68, v5 −0.10); (ii) prompt duyarlılığı (ham max−min 15.81 → kal 5.75 puan); (iii) TREC val→test kayması val sıralamasını çeviriyor (S3: val'de 5/5, testte kalibre 0/5 GA>0); (iv) SF seed std 2.27 puan ≥ kalibre fark. Hibrit (H02 +0.33) ve router (H04 +0.29; oracle tavanı +7.09) val'de öldü: tamamlayıcılık var, seçici yok | Replikasyon YEŞİL (K3), testte çıpa tutuyor (CR +0.45, AG −1.23 puan), valrep 1.0, ckpt ≤ 2.4e-6 |
| Aleyhte | H03 hem SF-8'in (−2.40) hem H01 kalibre LLM'in (−2.33 [−3.73, −0.95], betimsel) gerisinde. Yani yalnız en zayıf sıfır-etiket referansını geçiyor. Konunun hedefi olan hibrit/karar kuralı manipülasyonları öldü | "GEÇEMEDİ" etiketi P1'i gölgeleyebilir. P1 bilinen bir yön (8 etiket > ham sıfır-atış); yeni bilgi P2/P4/S3'te | Hiçbir kanıt yok |
| Tez taslağı | "LLM-damıtmalı sıfır-etiket SetFit, öğretmen LLM'i 9.1 puan geçer." (dar, kalibrasyonla zayıflıyor) | aşağıda | — |
| Hüküm | Önerilmez (iddia kalibre referans karşısında ayakta kalmıyor) | **Önerilir** | Reddedilir |

### 3a. Önerilen tez cümlesi (B)

> Dört küçük sınıflandırma görevinde (SST-2, CR, TREC, AG News) sınıf başına 8 etiketle eğitilen SetFit, 1.5B parametreli bir LLM'in ham
> sıfır-atış tahminini test setinde 11.5 puan [10.0, 13.0] geçiyor. Ancak bu açık, etiket gerektirmeyen bir önsel kalibrasyonla kapanıyor
> (Δ +0.1 [−1.2, +1.3]). Kalan işaret prompt şablonuna bağlı: kalibre dört şablonda Δ −0.9…+1.7 puan, hiçbiri anlamlı değil. Validation'da kurulan
> sıralamalar (özellikle TREC) teste taşınmıyor. "8 etiket mi, sıfır mı?" sorusunun cevabını etiket sayısından çok, sıfır-atış tarafının kalibre
> edilip edilmediği ve hangi prompt'un kullanıldığı belirliyor.

### 3b. Katkı adayları (B)
1. **Ön-kayıtlı, test kilidi bir kez açılan karşılaştırma protokolü:** CPU, 5 seed, 4 set, örnek bootstrap + seed başı McNemar + Holm. Hipotez kartları, bant tabanlı beklenti kapıları ve sapma beyanları bir arada.
2. **Kalibrasyonun açığı kapatması ve şablona bağlılığı:** testte kalibrasyon kazancı v1'de +11.0, v5'te ≈0. Mekanizma AG "World" yığılması olarak ölçüldü: etiket jetonu × şablon önseli (tahlil-tur2 §2).
3. **Prompt duyarlılığı dağılımı (5 şablon, test):** ham max−min 15.81 puan, kalibre 5.75. Ön-kayıtlı v1 ham dağılımın en kötüsü (5/5). Tek prompt'a dayanan "SetFit X puan önde" cümlesinin neden tek sayı olamayacağı.
4. **Val→test kayması uyarısı:** TREC'te val'de prompt'tan bağımsız görünen SF üstünlüğü testte yok. Sınıf karışımı bunun yalnız ≈2 puanını açıklıyor. Az-örnekli karar kurallarının val'e dayanarak kurulmasına karşı somut bir örnek.
5. **Negatif sonuçlar:** LLM sahte etiketleriyle hibrit (H02) ve güven-kaskadı router (H04) 8 etiketli SetFit'e katkı vermiyor. Router'da oracle tavanı +7.09 puanken yakalanan +0.29. Sıfır-etiket damıtma (H03) öğretmeni geçiyor ama kalibre LLM'in gerisinde.
6. **Maliyet ekseni (CPU, i7-1165G7):** SF çıkarımı 15–66 ms/örnek (s0 test), eğitim 1552 s (s0, 4 set; diğer seed'ler `metrics.json` `egitim_sure_sn`). LLM 1040–2054 ms/örnek (v1/v5 test) ve eğitim yok. Etiket maliyeti 8/sınıf'a karşı 0 (+100–400 etiketsiz metin).
7. *(Keşifsel, karar dışı)* Seçimsiz 5-şablon kalibre topluluğu testte 0.8743, SF − topluluk −4.26 [−5.43, −3.09]. Ön-kayıtlıydı ama val'de doğrulanmadı ve şablon tasarımı val tanısından etkilendi (M1). "Gelecek çalışma" kutusunda kalmalı, başlık iddiası olmamalı.

### 3c. Alternatif çıkışların tez taslakları (karşılaştırma için)
- **A:** "Etiketsiz LLM sahte etiketleriyle eğitilen sıfır-etiket SetFit, öğretmen LLM'i 9.1 puan [7.6, 10.6] geçer, 8 etiketli SetFit'in 2.4 puan gerisinde kalır."
  Katkı: damıtma reçetesi + maliyet. Zayıflık: kalibre LLM (0 etiket) H03'ten 2.3 puan iyi.
- **C:** Uygulanamaz (replikasyon ve test çıpası tutuyor).

## 4. Sınırlılıklar (makale taslağına)
1. **Test bir kez açıldı** (k5-test-v2…v5; dört kuyruk kullanıcı kesintileriyle bölündü, rc=96/−1 yarımlar dışlandı, test etiketi yarım koşumlarda okunmadı). Teste bakıp ayar, seçim ya da koşum yapılmadı.
2. **Aşama-3 İNCELE bulgusu:** 19/20 ihlal TREC'te yukarı yönde. Arıza değil, dağılım kayması diye teşhis edildi. Bantlar val'den kuruldu ve kaymayı kapsamıyordu. TREC val train'den bölündü.
3. **K4 bütçe çıkışı:** SF/hibrit kolunda durma sayacı 2/2, **LLM kolunda 1/2** (H05 Δ üretmez). Durma kuralı LLM kolunda harfiyen tetiklenmedi.
   Tek Δ ≥ 0.5 adayı (Qwen2.5-3B) bütçeye sığmadı.
4. **Bütçe ≈41.4/40 CPU-sa (tahmin; +%3.5 aşım, kabul edildi).** Damga toplamı: K5 test koşumları 21.41 sa (yarım v2 koşumunun 2.42 sa'i dahil, damgasız yarımlar hariç), K4 sonu 18.9.
5. **Tek LLM boyutu (Qwen2.5-1.5B-Instruct)**, yerel, CPU, fp32. Ticari API ve >3B kapsam dışı. Sonuç daha büyük LLM'lere genellenemez.
6. **CPU tek makine** (i7-1165G7). Süreler bu donanıma özgü.
7. **Seed sayısı 5.** SF seed std 2.27 puan (AG 4.11). Planın bootstrap'ı seed varyansını içermiyor (P3b duyarlı, §1b).
8. **P4 ve şablon karşılaştırmaları AG'de alt1000 üzerinde** (SE ≈ ±1.1 puan). v1 ve SF tam testte de raporlandı.
9. **Şablonlar faktöriyel değil.** v4/v5 farkının bileşenleri ayrıştırılamaz. v5 val etiketiyle seçilmiş "oracle-şablon"dur, ana sayı değildir.
10. **Kalibrasyon önsel boyu (U100/U400)** val'de görülmüş A3 sonucuna dayanıyor (M1 beyanı). H01 negatif kontrolü başarısız (+21.4 ≥ +20).
11. TREC 6 kaba sınıf (SetFit makalesindeki 50 ince sınıf değil). SST-2 ve TREC için hakemli çıpa yok.
12. Bu taslaktaki plan dışı analizler (iki düzeyli bootstrap, TREC karışım teşhisi, `E_*` satırları) betimseldir (k5-test-sonuc.md §5 S-1…S-4).

## 5. Başarısız denemeler (makalenin zorunlu bölümü için)

| kart | kol | val ölçümü | karar | öğrenilen |
|---|---|---|---|---|
| H02 hibrit (8 gold + 8 LLM sahte etiket/sınıf) | SF | 0.8468 ± 0.0067; Δ +0.33 (p=0.614) | **ÖLDÜR** (tur 1) | Doğru sahte etiketler bile 8-shot SetFit'e anlamlı bilgi eklemiyor. Teste girmedi |
| H04 güven-kaskadı router q=0.10 | SF | 0.8464 ± 0.0176; Δ +0.29 (p=0.408); oracle +7.09 | **ÖLDÜR** (tur 2) | SF güveni LLM'in nerede haklı olduğunu söylemiyor (devir isabeti .43–.64). Teste girmedi |
| H01 önsel kalibrasyonu U400 | LLM | 0.7920 ± 0.0032; Δ +9.32 vs llm0 | **İNCELE-teşhisli** (TUT değil) | Negatif kontrol +21.4 ≥ +20 → kazanç format önselini düzeltiyor, genel bir kalibrasyon kazancı değil. Testte P2 referansı oldu: 0.8304 ≈ SF |
| H05 prompt duyarlılığı | LLM (rapor) | ham .699–.835, kal .778–.833 | SET-DUYARLI (val) → **DUYARLI (test)** | Rapor kartı. v5 seçilmedi |
| H03 sıfır-etiket SetFit | öğretmen ekseni | 0.8098 ± 0.0121 | TUT (öğretmen ekseni) | Test: öğretmene +9.09, SF'ye −2.40, H01'e −2.33 |
| (aday, koşulmadı) Qwen2.5-3B, kalibre/v5 öğretmenli H03 | — | — | bütçe / seçim tuzağı | tahlil-tur2 §5c |

## 6. Kanıt paketi kontrolü (D5) — K6 öncesi

| öğe | durum | eksik / kim |
|---|---|---|
| Günlük `gunluk/deney-gunlugu.md` | var | K5 satırları (test sonucu, bu karar) **şef** ekler |
| Replikasyon `sonuclar/replikasyon*.md` | var (YEŞİL) | S5 test çıpası satırı eklenebilir (şef/kanit-cikarici) |
| Ablasyon `sonuclar/ablasyon.csv` | **bu turda üretildi**: 37 satır (val: SF zinciri, H04 iç + q eğrisi, H01 iç A1–A3 + negatif kontrol, H05 kalibrasyon; test: H01 ve 5 şablon kalibrasyon ablasyonu) | Eksik (yeni koşum gerekirdi, yapılmadı): H03 bileşen ablasyonları (sahte etiket sayısı, kalibre öğretmen); v4/v5 negatif kontrol mekanizma testi (tahlil-tur2 §2b-2); şablon faktöriyel ayrıştırması. Beyan edilir |
| ≥3 seed istatistik | SF/H03/H01 n=5. LLM deterministik (şablon başına n=1) | — |
| Başarısız denemeler tablosu | §5 | — |
| Leaderboard val + test ayrı | `leaderboard-val-k5.*` (yeni; eski `leaderboard.md` değişmedi), `leaderboard-test.*`, `-test-alt1000.*`, `-test-kal-alt1000.*` | Not: val leaderboard'da `-test` satırlarının val_acc_ort'u LLM kollarında 100/50'lik yeniden-üretim alt kümesidir, makalede kullanılmaz. Kal tablosunda SF satırı yok (anahtar yok) |
