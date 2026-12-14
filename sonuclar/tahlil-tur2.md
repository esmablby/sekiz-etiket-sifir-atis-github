# Tahlil — K4 tur 2 (deney-tahlilci, mod 2)

*2026-10-19. Girdiler: H04/H05 kartları (ön-kayıtlı üst kısım DEĞİŞTİRİLMEDİ), SIRALAMA.md, `sonuclar/h04-router.md`, `h05-duman.md`,
beklenti-tur2-*.md, leaderboard(.md, lb_val_acc_*), `orkestrasyon_durumu.md`, günlük, H05 aşama-3 koşumları (`tur2-v2`):
`20261018-213451_H05_prompt_v2_s0`, `20261019-001413_…_v3_s0`, `20261019-005627_…_v4_s0`, `20261019-015540_…_v5_s0`; v1 = `onbellek/llm0`
(baseline_llm0 + ALT-1). Önbellekler `onbellek/llm0_p{2..5}`.
Betikler (hepsi önbellek son-işlemi, model çağrısı yok, test açılmadı):
`varyantlar/H05_prompt/duyarlilik_rapor.py --kuyruk tur2-v2 --asama 3` (kod değişmedi; yalnız kuyruk argümanı) → `sonuclar/h05-prompt-duyarlilik.md`;
`scripts/tahlil_tur2.py` (yeni) → `sonuclar/tahlil-tur2-veri.json` (mekanizma, SF−LLM bootstrap GA, keşifsel router).
İki betik aynı sayıları verdi (v1 kal 0.7902 vs H01-U400 0.7920: önsel U0[:100]'den, kart gereği). Karar şefindir.*

## 0. Özet karar tablosu

| Kart | Tür | Ölçülen (val) | Kart kuralı | Kırmızı bayrak | **Öneri** |
|---|---|---|---|---|---|
| H04 router q=0.10 | SF kolu | 0.8464 ± 0.0176 (n=5); Δ +0.29 (p=0.408, 2/5 > 0) | kill (i) ve (ii) tetiklendi; (iii) geçti | yok (oracle/sağlık ihlali 0) | **ÖLDÜR** (şef 20:55 kararıyla aynı) |
| H05 prompt duyarlılığı | RAPOR (n=5 şablon) | ham 0.699–0.835 (max−min 13.6); kal 0.778–0.833 (max−min 5.5) | E1 ort ✓ / set 0/4 ✓; E2 ✓ (4/4); E3 ✓; E4 ✓; E5 raporlandı; G1/G3 geçti; G2 v3'te 4/4 sette tetik (raporda kalır) | İNCELE (1)(2)(3) yok; KIRMIZI yok | Sonuç sınıfı **SET-DUYARLI** (betik); İNCELE gerekmez |

Kırmızı bayrak sayısı: **5** (hiçbiri arıza değil): (B1) v3 G2 dört sette (duman yalnız TREC'i göstermişti); (B2) E1 set-düzeyi
aralıklar dört sette aşıldı (beklenenden duyarlı); (B3) v1 ham dağılımın en kötüsü (5/5) → baseline_llm0 kötümser uçta; (B4) SAĞLAM/SET-DUYARLI
tanımları kartta örtüşüyor; (B5) router sonucu LLM bileşeninin şablonuna ve önsel alt kümesine duyarlı (§3.3).

---

## 1. H05 — ölçüm

### 1a. 5 şablon × 4 set (val_acc; ham / kalibre U0[:100])

| şablon | SST-2 | CR | TREC | AG | **ort ham** | **ort kal** | min etiket kütlesi |
|---|---|---|---|---|---|---|---|
| v1 (ön-kayıtlı ref.) | .778 / .860 | .807 / .811 | .638 / .644 | .572 / .846 | **0.6988** | **0.7902** | .906 (TREC) |
| v2 verbalizer | .910 / .910 | .874 / .821 | .738 / .708 | .466 / .808 | 0.7469 | 0.8116 | .924 |
| v3 asgari | .880 / .912 | .897 / .867 | .476 / .600 | .792 / .840 | 0.7613 | 0.8048 | **.069** (G2) |
| v4 parafraz+metin-önce | .750 / .860 | .718 / .774 | .506 / .612 | .870 / .864 | 0.7109 | 0.7775 | .995 |
| v5 soru-cevap | .896 / .908 | .880 / .877 | .686 / .646 | .878 / .900 | **0.8351** | **0.8328** | .957 |
| 5-şablon ort. | .843 / .890 | .835 / .830 | .609 / .642 | .716 / .852 | 0.7506 | 0.8034 | |
| **SF-8 (5 seed)** | .874 | .887 | .766 | .847 | **0.8436** | | |

Özet istatistik: ham ort std 4.80 puan, kal ort std 1.89 puan. SF'nin kendi seed std'si 1.66. Kalibre LLM'in prompt varyansı ≈ SF'nin örneklem varyansı.
v1 sırası: ham 5/5 (en kötü), kal 4/5. Kartın "kötümser prompt" notu kalibre sıraya bağlı, bu yüzden **tetiklenmedi**. Ham için yine de beyan edilmeli (B3).

### 1b. Ön-kayıtlı beklentiler (betik)

| | Beklenen | Ölçülen | Hüküm |
|---|---|---|---|
| E1 ham ort max−min | [3, 15] | 13.63 | TUTTU |
| E1 set ham max−min | SST-2/CR [2,15], TREC [3,20], AG [5,30] | 16.0 / 17.9 / 26.2 / 41.2 | **4/4 üst sınır aşıldı** (İNCELE eşiği 50'nin altında) |
| E2 std(kal) < std(ham) | ort + ≥3/4 set | 1.89 < 4.80; 4/4 set (kal max−min 5.2 / 10.3 / 10.8 / 9.2) | TUTTU |
| E3 SF > LLM-kal | ort 5/5; TREC, CR 5/5; SST-2/AG'de ≥1 dönüş | ort 5/5; CR 5/5, TREC 5/5; SST-2 2/5 (3 dönüş), AG 3/5 (2 dönüş) | TUTTU |
| E4 v3 AG TV < v1 | < 0.362 | 0.122 | TUTTU |
| E5 TREC etiket kütlesi | yön yok | v1 .906, v2 .924, v3 **.069**, v4 .998, v5 .957 | raporlandı |
| G1 / G3 | uyum 1.0, \|Δ\| ≤ 1e-4; determinizm | duman: 1.000, 3.1e-5; fark 0 | GEÇTİ |
| G2 kütle < 0.50 | — | v3: SST-2 .315, CR .492, TREC .069, AG .082 | tetik → kart gereği **raporda kalır** (B1) |

İNCELE: (1) > 0.894 yok (maks v5 kal 0.833); (2) set max−min > 50 yok (maks AG 41.2); (3) tüm setlerde < 1 hayır. KIRMIZI tam-FT aşımı yok:
v5 kal AG 0.900 < 0.938. Aşama-2'deki 47/50 ihlali tam val'de kapandı.

**Sonuç sınıfı: SET-DUYARLI.** Kal ortalamada 5/5 şablonda SF önde. SST-2'de 3, AG'de 2 şablonda işaret dönüyor.
**(B4) Tanım örtüşmesi:** kartın SAĞLAM metni ("ort 5/5 ve TREC ile CR'de 5/5") de harfiyen sağlanıyor. SET-DUYARLI ise "en az bir sette dönüş"
diyor ve o da sağlanıyor. Kart E3'te beklenen sınıfı SET-DUYARLI olarak adlandırdığından betik önceliği DUYARLI > SET-DUYARLI > SAĞLAM. Bu seçim
daha bilgilendirici ve daha temkinli olan okuma. Makalede iki tanımın örtüştüğü dipnotla yazılmalı.

**DUYARLI sınırına uzaklık (bootstrap, 2000 örnek-yeniden-örnekleme, set içinde; SF örnek başı 5-seed ort doğruluk):**

| SF − LLM (puan) | ort [%95 GA] | SST-2 | CR | TREC | AG |
|---|---|---|---|---|---|
| v1 ham | **+14.5** [+12.4, +16.5] | +9.6 | +8.0 | +12.8 | +27.5 |
| v1 kal | +5.3 [+3.6, +7.1] | +1.4 | +7.6 | +12.2 | +0.1 |
| v2 kal | +3.2 [+1.4, +5.0] | −3.6* | +6.6 | +5.8 | +3.9 |
| v3 kal | +3.9 [+2.2, +5.6] | −3.8* | +2.0 | +16.6 | +0.7 |
| v4 kal | +6.6 [+4.8, +8.5] | +1.4 | +11.3 | +15.4 | −1.7 |
| v5 ham | **+0.85 [−0.59, +2.30]** | −2.2 | +0.7 | +8.0 | −3.1* |
| v5 kal | **+1.08 [−0.40, +2.56]** | −3.4* | +1.0 | +12.0 | −5.3* |
| 5-şablon ort. kal | +4.0 [+2.7, +5.4] | −1.6 | +5.7 | +12.4 | −0.5 |

(* GA 0'ı dışlıyor, LLM lehine.) Nokta kestirimde sınıf SET-DUYARLI. Ancak v5'te SF'nin ortalama üstünlüğü istatistiksel olarak sıfırdan ayrılmıyor.
DUYARLI sınırı nokta kestirimde 1.1 puan uzakta, GA içinde ise erişilebilir.

## 2. Kritik bulgu — v5 ham 0.835 ve "etiket-jetonu önseli"nin şablona bağlılığı

### 2a. Mekanizma tablosu (ham val; çoğunluk = en sık tahmin edilen sınıfın oranı)

| şablon | SST-2 çoğ. (sınıf) / TV | CR çoğ. / TV | TREC çoğ. / TV / ECE | AG çoğ. (sınıf) / TV / ECE | AG U100 merkez önsel World | AG içerik-serbest World |
|---|---|---|---|---|---|---|
| gold | .52 neg | .36 neg | desc .21 | .25 | — | — |
| v1 | .700 neg / .222 | .538 neg / .179 | .336 desc / .132 / .213 | **.612 World** / .362 / .316 | **+4.38** | +10.7 |
| v2 | .552 neg / .074 | .568 pos / .073 | .254 desc / .070 / .151 | **.678 World** / .428 / .431 | **+5.76** | +12.9 |
| v3 | .598 neg / .120 | .591 pos / .050 | .364 desc / .284 / .201 | .354 World / .122 / .050 | +0.87 | +2.6 |
| v4 | **.728 neg** / .250 | **.641 neg** / .282 | **.504 desc** / .290 / **.430** | .286 World / .066 / .108 | −0.37 | +8.4 |
| v5 | .558 neg / .080 | .555 pos / .086 | .268 hum / .110 / .201 | .316 Business / .072 / .091 | −3.10 | +3.2 |

(CR gold %36 negatif / %64 pozitif, TREC desc 107/500.)

### 2b. Okuma

1. **AG "World" yığılması şablona bağlı, modelin sabit bir özelliği değil.** Yığılma yalnız iki şablonda var: talimat önce, etiket açıklaması var, metin
   sonda (v1 .612, v2 .678). Açıklama çıkarılınca büyük ölçüde kalkıyor (v3 .354; E4 tuttu). Metin önce verilince tamamen kalkıyor (v4 .286, v5 Business
   .316; TV .066/.072). v1'in AG ham hatasının (0.572) neredeyse tamamı format kaynaklı. Aynı model v5 formatında ham 0.878 veriyor. Bu değer SF-8'in
   (0.847) üstünde (GA LLM lehine, −3.1 [−5.4, −0.8]).
2. **H01 negatif-kontrol başarısızlığı yeniden okunmalı.** Tur 1'deki teşhis "alan-bağımsız etiket-jetonu önseli" idi: SST-2 metinlerinin 377/400'ü AG
   prompt'unda World'e gidiyordu. İçerik-serbest önselde World eğilimi beş şablonun hepsinde var (+2.6…+12.9). Ama bu eğilimin **gerçek metinde yaşayıp
   yaşamadığı** formata bağlı. U100 (gerçek AG metni) merkezlenmiş World önseli v1 +4.38, v2 +5.76; v3 +0.87, v4 −0.37, v5 −3.10. Yani önsel jetonda
   değil, **jeton × şablon etkileşiminde**. Metin-önce formatlarda içerik sinyali boş-girdi eğilimini bastırıyor. Doğru iddia: "Qwen2.5-1.5B'nin v1 formatında,
   girdiden büyük ölçüde bağımsız bir World önseli var." H01'in +9.3'ü bu formatın düzeltmesi, genel bir LLM kalibrasyon kazancı değil. v5'te kalibrasyon
   kazancı −0.2 (0.835 → 0.833). İddia daha da daralır (D-grubu).
   *Mekanizma testi (öneri, ≈0.2 CPU-sa, K5 ablasyonu):* H01-(e) negatif kontrolünü (SST-2 U400 metni, AG prompt'u) v4 ve v5 için tekrarla.
   Öngörü: World oranı ≪ 0.94 ve Δ_neg ≪ +20. Bu ön-kayda alınabilir, çünkü sonucu henüz görülmedi.
3. **v4 neden kötü?** Format arızası değil: etiket kütlesi .995–.999, model emin. v4 aynı tür önseli **başka setlere taşıyor**. "negative" yığılması SST-2'de
   .728 (pozitif recall .521) ve CR'de .641 (gold .36; pozitif recall .560), "description" yığılması TREC'te .504 (entities recall .172, human .186; ECE
   .430, en kötü). AG'yi ise temizliyor. Yani v4 "metin-önce" olduğu hâlde, etiket açıklaması uzun ve kapanış "Reply with one label." olduğunda başka
   sınıflara önsel yığıyor. Kalibrasyon SST-2'yi kurtarıyor (.860 = v1 kal). CR'de kurtaramıyor (.774), çünkü U100 log-ortalama önseli (+1.17 negatif)
   val'deki yığılmayı küçük kestiriyor: CR U havuzu pozitif ağırlıklı ve log-ortalama kuyruktan etkileniyor. TREC'te de kurtaramıyor (.612; entities
   anlamsal karışıklığı, tur 1 §5). **Sonuç:** "metin-önce" tek başına açıklayıcı değil. v4 ile v5 arasında üç şey birden değişiyor: açıklama var/yok,
   sistem mesajı, soru-cevap kapanışı ("Answer:"). Şablonlar faktöriyel olmadığından hangisinin etkili olduğu **ayrıştırılamaz** (kart beyanı; I-grubu).
4. **v5 neden iyi?** Bütün setlerde en düşük önsel bozulması (ham TV ≤ .110, çoğunluk ≤ .56), yüksek etiket kütlesi (≥ .957), ham ≈ kal. "Answer:"
   kapanışı ve kısa, açıklamasız etiket listesi modelin cevap jetonunu doğrudan etiket kümesine yönlendiriyor (TREC kütlesi .957 vs v1 .906). TREC'te
   v5 de SF'nin 8–12 puan gerisinde, desc recall .364. TREC açığı şablondan bağımsız: kal +5.8…+16.6, 5/5 GA > 0.
5. **Kalibrasyonun rolü değişiyor.** Önsel-bozuk şablonlarda büyük kazanç (v1 +9.1, v4 +6.7, v2 +6.5). Temiz şablonda sıfır ya da negatif (v5 −0.2;
   TREC −4.0, CR −0.3). Kalibrasyon bir "şablon eşitleyicisi": std 4.80 → 1.89. Ama en iyi şablonun üstüne bir şey eklemiyor. TREC'te dört şablonda
   zarar veriyor ya da nötr (v2 −3.0, v5 −4.0).

## 3. Seçim tuzağı — v5 bir "oracle-şablon"dur

### 3a. Ne anlama geliyor
- Kart açık: şablon **seçilmez**; LLM kolunun referansı v1. v5 val'de, 1801 gold etiketle, beş aday arasından seçilerek bulundu. Sıfır-atış bir
  kullanıcının elinde bu etiketler yok (Perez vd. 2021 "true few-shot"). v5'i LLM ebeveyni yapmak, LLM koluna SF'nin hiç almadığı bir etiketli-dev
  avantajı verir. Konunun "8 etiket vs 0 etiket" önermesi bozulur. Aynı ilke A9'u ve H04-A4'ü dışlattı.
- **Örnek-düzeyi kazanan laneti küçük:** split-half (1000 tabakalı yarı): A yarısında seçilen şablon ham 1000/1000, kal 997/1000 v5. A→B iyimserliği
  +0.07 / +0.01 puan (scratch betik; `tahlil_tur2.sablon_oku` ile). Yani v5'in val üstünlüğü bu val'de gerçek ve teste büyük olasılıkla taşınır.
  **Sorun istatistiksel değil, protokoleldir:** seçim etiket gerektirir ve 5'lik örneklemin maksimumu "makul prompt dağılımı"nın üst kuyruğudur.
  Tipik bir kullanıcının prompt'u değildir.

### 3b. K5'te testte raporlanacak LLM temsilleri (öneri, ön-kayıt: test açılmadan dondurulmalı)
1. **Ana LLM satırı: v1 ham + v1 kal** (ön-kayıtlı referans; kal = U0[:100] ve H01 U400; ikisi de etiketsiz).
2. **Dağılım satırı: 5 şablonun hepsi**, ham ve kal; ort, std, min, max, medyan. Karar kuralı bu dağılım üzerinden yazılır.
3. **"Oracle-şablon" satırı:** val'de en iyi (v5). Açıkça "val etiketiyle seçilmiş üst referans; 0-etiket önermesi dışı" etiketiyle verilir. Ana sayı olmaz,
   karar kuralına girmez (kart metni: "max, val'de seçilmiş üst referanstır").
4. (İsteğe bağlı, **bu tahlilde val'de HESAPLANMADI**, ön-kayıt için) **seçimsiz şablon topluluğu:** 5 şablonun kalibre log-olasılıklarının ortalaması.
   Etiket gerektirmez, test maliyeti dağılım koşumlarının içinde (0 ek CPU). Val sonucuna bakılmadan ön-kayda alınırsa meşru bir "prompt-sağlam LLM"
   temsili olur. Bakılırsa keşifsel kalır.

### 3c. Karar kuralına ("ne zaman hangisi") etkisi
- **Prompt'a sağlam:** TREC'te (soru tipi, 6 ince sınıf) SF her şablonda önde (kal +5.8…+16.6, ham +2.8…+29.0). CR'de SF 5/5 önde (kal +1.0…+11.3;
  v3/v5'te GA 0'ı kapsıyor).
- **Prompt-koşullu:** SST-2'de LLM-kal 3/5 şablonda SF'yi anlamlı geçiyor (−3.4…−3.8), 2/5'te başa baş (+1.4). AG'de aralık −5.3…+3.9, şablon ort −0.5.
  Bu iki sette ancak "SF ≈ LLM-kal, işaret prompt'a bağlı" yazılabilir.
- **Ortalama:** SF − LLM farkı ham 0.85…14.5 puan, kal 1.1…6.6 puan. v1 (ham +14.5) dağılımın kötümser ucu, v5 (ham +0.85, GA 0'ı kapsıyor) iyimser ucu.
  Makalenin "SetFit-8 sıfır-atış LLM'i X puan geçer" cümlesi tek sayı olamaz. Doğru biçim: "kalibre LLM'e karşı medyan +3.9 puan (5 şablonda 1.1–6.6);
  kazancın tamamı TREC/CR'den geliyor".

## 4. H04 — kısa tahlil (ÖLDÜR, şef kararı 20:55 ile aynı)

- **Ölçüm:** 0.8464 ± 0.0176; Δ +0.29 (eşli t p=0.408, Wilcoxon 0.812; Δ_k −0.13/+1.08/+1.00/−0.15/−0.37). Kill (i) Δ ≤ +0.5 ve (ii) 3/5 seed ≤ 0,
  ikisi de tetiklendi. (iii) altyapı denetimi geçti: q=0 → SF, q=1 → H01 birebir. Beklenen aralık +0.2…+1.4'ün alt ucunda.
- **Yanlış-seçim:** tavan oracle 0.9173 (+7.37). Router bu boşluğun yalnız %4'ünü yakalıyor (seed-başı −2…+14 %). Devredilen dilimde isabet
  (yararlı/(yararlı+zararlı)): SST-2 .635, AG .589, TREC .533, CR .430. CR'de devir zarar veriyor: SF'nin düşük güvenli dilimi .647, LLM .573.
  TREC'te iki model de dilimde yazı-tura düzeyinde (.448 / .476). **Darboğaz LLM'in kalitesi değil, seçicinin bilgisi.** SF'nin maks-olasılığı LLM'in
  nerede haklı olduğunu söylemiyor. A3 (+0.57) ve A4 etiketli-dev (+0.60) de kartın eşiğini zar zor geçiyor. A4 zaten 8-etiket önermesi dışında.
- **Keşifsel (LEADERBOARD DIŞI, 0 CPU, karar değiştirmez):** H05 koşullu eki kart gereği uygulanmaz, çünkü H04 TUT almadı. Aynı q=0.10 kuralını LLM
  bileşeni = şablon p (U0[:100] kalibre, 5 seed'e ortak önsel) ile hesapladım:

  | LLM bileşeni | router ort | Δ vs SF | Δ_k > 0 | oracle | devir isabeti |
  |---|---|---|---|---|---|
  | H01_k (gerçek H04, U400_k) | 0.8464 | +0.29 | 2/5 | 0.9173 | — |
  | v1 kal (U0[:100]) | 0.8440 | +0.05 | 2/5 | 0.9162 | .519 |
  | v2 kal | 0.8504 | +0.68 | 4/5 | 0.9269 | .591 |
  | v3 kal | 0.8496 | +0.60 | 5/5 | 0.9206 | .587 |
  | v4 kal | 0.8431 | −0.04 | 3/5 | 0.9154 | .512 |
  | **v5 kal (oracle-şablon)** | 0.8498 | **+0.63** | 4/5 | 0.9175 | .586 |
  | v5 ham | 0.8479 | +0.43 | 4/5 | 0.9203 | .559 |

  Okuma: router Δ'nın şablon dağılımı −0.04…+0.68 (ort +0.38). 3/5 şablon kill eşiğini (+0.5) geçerdi, ama bu post-hoc bir okuma ve v5 seçimi
  val'e dayanıyor → **H04 ÖLDÜR'ü değiştirmez.** Ayrıca aynı v1 için U400_k → U0[:100] geçişi Δ'yı +0.29'dan +0.05'e indiriyor (B5). Router sonucu
  hem prompt'a hem önsel alt kümesine duyarlı, bu da "router işe yarar" iddiasını daha da zayıflatıyor. Oracle tavanı şablondan bağımsız (.915–.927).
  Tamamlayıcılık sağlam, seçici zayıf.
- **Öğrenilen:** SF güvenine dayalı etiketsiz kaskad, 8 etiketli SF'ye anlamlı katkı vermiyor. Tavan +7.4 ama yakalanan +0.3. Kalibrasyon router'ı
  ham sürüme göre +0.6 iyileştiriyor (A1 −0.34), ama SF'nin belirsizlik sinyali LLM'in doğruluğunu öngörmüyor (isabet .43–.64).

## 5. Durma kuralı, bütçe ve tur 3

### 5a. Sayaçlar
| Kol | Tur 1 | Tur 2 | Sayaç |
|---|---|---|---|
| SF/hibrit | H02 +0.33 (ÖLDÜR) | H04 +0.29 (ÖLDÜR) | **2/2 → durdu** |
| LLM | H01 +9.32 ölçüldü (İNCELE) → 0/2 | H05 Δ üretmez (rapor) → 1/2 (şef 20:30) | **1/2** |

Kural harfiyen uygulanırsa K5'e geçmek için LLM kolunda bir tur daha (Δ < 0.5) ya da bütçe çıkışı gerekiyor.

### 5b. Bütçe
- Harcanan: tur 1 12.48 + tur 2 (aşama 1–2 ≈1.2, tur2-fg duman ≈0.1, tur2-v2 5.13, H04 ≈0) ≈ 6.4 → **≈ 18.9 / 40 CPU-sa**, tur 2/8.
  Tur 2 tahmini 4.8–5.3 sa idi. Aşım ≈ +1.2 sa, nedeni v2'nin çok-jetonlu yolu (2.66 sa, örnek başına 2.8×).
- konu.md: "40 CPU-sa, **K4'ten sayılır**", bir K4 çıkış koşulu olarak yazılmış. K5 testinin dahil olup olmadığı açık değil. **Önerim: dahil say**
  (tek CPU, tek hesaplama bütçesi; muhafazakâr okuma). Aşağıdaki K5 planı ≈ 17.5 sa → 18.9 + 17.5 ≈ **36.4 / 40**. Kalan ≈ 3.6 sa.

### 5c. Tur 3 adayları
| Aday | Kol | Beklenen | Val maliyeti | **K5 test maliyeti** | Değerlendirme |
|---|---|---|---|---|---|
| (a) Qwen2.5-3B, v1 (+ şablon dağılımı) | LLM | Δ büyük olasılıkla ≥ 0.5 (ölçek), ama "daha büyük model kazandı" katkı değil (kütüphane A4); çıpa yok | v1: val 1801 × ≈3.5 s ≈ 1.75 + U100 ≈ 0.4 + indirme/duman ≈ 0.4 → ≈ 2.5 sa; 5 şablon ≈ 11–14 sa | v1 tam test ≈ 2 × 5.4 ≈ **10.7 sa**; dağılım ≈ +17 sa | Bütçeye sığmıyor (2.5 + 10.7 + K5 17.5 + 18.9 ≈ 49.6). H05 gösterdi ki LLM tarafındaki baskın belirsizlik **ölçek değil prompt** (ham ±6.8). Ölçek noktası tek prompt'la yine aynı itiraza açık. |
| (b) Kalibre öğretmenli H03 | SF/öğretmen ekseni | +0…+1 (öğretmen ekseni); LLM sayacını ilerletmez | ≈ 2.5 sa | +3.4 sa (5 seed yeniden eğitim) | Düşük değer. SF kolu zaten durdu. |
| (c) v5 öğretmenli H03 | öğretmen ekseni | H03'ten iyi olabilir (v5 ham AG .878, SST-2 .896) | ≈ 2.5 sa | +3.4 sa | **Seçim tuzağı:** öğretmen val etiketiyle seçilmiş olur, "0 etiket" iddiası çöker. Ancak "oracle-öğretmen" olarak keşifsel. Reddedilmeli. |
| (d) Tur 3 yok → K5 | — | — | 0 | K5 planı ≈ 17.5 sa | **ÖNERİLEN** |

**Tek net öneri: (d) tur 3 açılmasın, K5'e geçilsin. Gerekçe bütçe çıkışı; LLM kolu sayacı 1/2 olarak beyan edilir, 2/2 diye yazılmaz.**
Gerekçe: (1) SF kolu 2/2'de durdu. (2) LLM kolunda Δ ≥ 0.5 verebilecek tek aday (3B), K5 testiyle birlikte bütçeyi ≈ 10 sa aşıyor. Bütçeye sığan
adaylar (b, c) ya hiçbir kolu ilerletmiyor ya da seçim tuzağına düşüyor. (3) H05'in açtığı asıl risk, yani karar kuralının prompt'a bağlılığı, yeni bir
val kartıyla değil, **K5'te dağılımın testte ölçülmesiyle** kapanır. Kalan bütçe en iyi oraya harcanır. (4) Bütçe K5 dahil sayılmasa bile 3B'nin test
maliyeti (≥10.7 sa) pratikte aynı sonuca götürür.
Şef kuralı harfiyen isterse en ucuz meşru seçenek, val'de **henüz hesaplanmamış** "seçimsiz şablon topluluğu"nu (§3b-4) 0-CPU'luk bir LLM-kolu kartı
olarak ön-kayda almaktır. Ancak ebeveyni (zincirin TUT'lu en iyisi, baseline_llm0 0.6988) ham olduğundan Δ ≥ 0.5 neredeyse kesin ve sayaç sıfırlanır.
Önerilmez.

## 6. K5 test planı (test kilidi K5'te açılır; plan test açılmadan dondurulmalı)

Kontrol: `runs/*baseline_setfit*/checkpoints/` **boş**, model kaydedilmemiş. SF test için 5 seed yeniden eğitim gerekiyor.

| # | Koşum | İçerik | Süre kestirimi (ölçülmüş ms/örnek'ten) | CPU-sa |
|---|---|---|---|---|
| 1 | SF-8, 5 seed | Yeniden eğitim (1618 s/seed) + **val yeniden üretim denetimi** (val preds aşama-3 ile birebir; değilse TEKRARLANAMADI bayrağı, 79 s) + test çıkarımı (1821×34 + 753×38 + 500×18 + 7600×84 ms ≈ 738 s). Bu sefer model kaydedilsin. | ≈ 2435 s/seed | **≈ 3.4** |
| 2 | LLM v1 tam test (ana satır) | 1821 / 753 / 500 / 7600; ham + kal (U0[:100] ve U400 önselleri önbellekte, U∩test=0). ms: 1438 / 1528 / 2211 / 1901 → AG tek başına 4.0 sa | 19 323 s | **≈ 5.4** |
| 3 | LLM v2–v5 dağılımı | SST-2/CR/TREC tam test + **AG tabakalı 1000** (seed sabit, test açılmadan dondurulur; v1 bu alt kümede tam testten okunur). v2 4.45 sa (çok-jetonlu), v3 1.24, v4 1.65, v5 1.38 | 31 400 s | **≈ 8.7** |
| — | Ara toplam (zorunlu) | | | **≈ 17.5** (kuyruk ek yüküyle ≈ 18.4) |
| 4 (ops.) | H03 test, 5 seed | Sıfır-etiket noktası (TUT, öğretmen ekseni). P_k sabit, yeniden eğitim | | +3.4 → toplam ≈ 39.8/40, sınırda |
| 5 (ops.) | Negatif kontrol v4/v5 (val, mekanizma) | §2b-2 öngörüsü; SST-2 U400 × AG prompt'u | | +0.2–0.3 |

Testte AG'nin 5 şablonun hepsinde tam koşması (≈ +20 sa) bütçeyi aşar. AG-1000 alt kümesi (SE ≈ ±1.1 puan) dağılım için yeterli. Ana v1 satırı ve SF
tam AG'de kalır, literatür karşılaştırması korunur. İstatistik: SF (5 seed) vs LLM (deterministik) için örnek-bootstrap GA + McNemar (seed başı). Dağılım
için şablon başına SF−LLM GA (§1b'deki tabloyla aynı betik, test bölümü). Val→test düşüşü her satır için raporlanır.
H04 (ÖLDÜR) ve H02 (ÖLDÜR) teste girmez. Başarısız denemeler tablosunda val sayılarıyla kalır.

## 7. S / D / I (tur 2 eki)

**S:** SF-8, 5 prompt şablonunun hepsinde kalibre sıfır-atış LLM'i ortalamada geçiyor (val; +1.1…+6.6). TREC'te prompt'tan bağımsız +5.8…+16.6.
Ham sıfır-atış doğruluğu şablona göre 13.6 puan değişiyor, kalibrasyon bunu 5.5'e indiriyor (std 4.80 → 1.89). Güven-kaskadı router SF'yi iyileştirmiyor
(+0.29, p=0.41).
**D:** v5'te SF−LLM farkı GA içinde 0 (ham +0.85 [−0.6, +2.3]). SST-2'de LLM-kal 3/5 şablonda önde. Router Δ şablona göre −0.04…+0.68 (keşifsel).
World yığılmasının "talimat-önce + açıklama" formatına bağlı olduğu (v1/v2 vs v3/v4/v5) faktöriyel olmayan 5 şablondan çıkarılıyor.
**I:** "v5 en iyi prompt'tur / LLM kolunun yeni referansıdır" (val-seçimi). "LLM'in etiket önseli modelin/jetonun özelliğidir" (şablona bağlı).
"Metin-önce sıralama yığılmayı giderir" (v4 başka sınıflara yığıyor; faktöriyel değil). "Router prompt seçilirse çalışır" (post-hoc). Test hakkında her şey.

## 8. Kart Sonuç bölümü için önerilen metin (H05; şef yazar)
- Koşumlar: tur2-v2 aşama 3: `20261018-213451_H05_prompt_v2_s0`, `20261019-001413_H05_prompt_v3_s0`, `20261019-005627_H05_prompt_v4_s0`,
  `20261019-015540_H05_prompt_v5_s0`; v1 = `onbellek/llm0` (U0[:100] önseli). Analiz: `sonuclar/h05-prompt-duyarlilik.md`, `sonuclar/tahlil-tur2.md`.
- Ölçülen: ham val_acc_ort v1 .6988 / v2 .7469 / v3 .7613 / v4 .7109 / v5 .8351. Kal .7902 / .8116 / .8048 / .7775 / .8328. SF .8436.
- Sonuç sınıfı: **SET-DUYARLI** (SAĞLAM metni de sağlanıyor, tanımlar örtüşüyor; betik önceliği). E1 ort tuttu, set düzeyi 4/4 aşıldı. E2, E3, E4 tuttu.
  E5: TREC kütlesi .069–.998. G2 v3'te 4 sette tetiklendi, raporda kaldı. İNCELE yok.
- Öğrenilen: Sıfır-atış 1.5B LLM'in ham başarımı prompt formatına 13.6 puan duyarlı. v1 bu dağılımın en kötüsü. AG World yığılması formata bağlı, modele
  değil. Kalibrasyon şablonları eşitliyor ama en iyi şablona bir şey eklemiyor. SF'nin TREC üstünlüğü prompt'tan bağımsız, SST-2/AG'deki sıralama ise prompt'a bağlı.

## 9. Günlük için önerilen tur 2 satırları (şef yazar)

Tur tablosu:
```
| 2 | 2026-10-18 | H04 | baseline_setfit → H04_router_q10 | 20261018-200330_H04_router_q10_s0 – 200332…s4 (tur2-h04-v2 aşama 3) | 0.8464 ± 0.0176 (n=5) | +0.29 (p=0.408; 2/5 > 0) | ÖLDÜR | Oracle tavanı +7.37 ama yakalanan +0.29; devir isabeti .43–.64 → darboğaz seçici (SF güveni LLM'in doğruluğunu öngörmüyor). Keşifsel: LLM bileşeninin şablonuna göre Δ −0.04…+0.68 |
| 2 | 2026-10-18/19 | H05 (rapor) | baseline_llm0 (v1) → H05_prompt_v2…v5 | 20261018-213451_v2, 20261019-001413_v3, 20261019-005627_v4, 20261019-015540_v5 (tur2-v2 aşama 3) | ham ort .699–.835 (max−min 13.6); kal .778–.833 (std 4.80→1.89); n=5 şablon, deterministik | Δ yok (rapor) | SET-DUYARLI | v1 ham en kötü şablon. AG World yığılması formata bağlı (v5 ham AG .878 > SF .847). SF'nin TREC üstünlüğü 5/5 şablonda. v5 = oracle-şablon, seçilmez |
```
Arıza / beklenti ihlali:
```
| 2026-10-18 20:12 | H05 v3 TREC etiket kütlesi 0.145 (duman; tam val'de SST-2 .315, CR .492, TREC .069, AG .082) | H05 G2 | ilk-jeton dağılımı tanısı | v3'te sistem mesajı/kapanış yok → model "The…" cümlesiyle başlıyor (şablon özelliği) | yok (kart: raporda kalır) | yok |
| 2026-10-18 20:09 | v2 örnek başına 2.8× yavaş (çok-jetonlu etiket) | H05 bütçe | ms/örnek ölçümü | ALT-1 çekirdeğinin çok-jetonlu yedek yolu toplu değil | yok (çekirdek kopyalanmadı); tur 2 ≈ +1.2 sa aşım | yok |
| 2026-10-18 ≈20:02 (saat şefçe doğrulanmalı) | tur2-h04 iki denetim koşumu rc=96 (yetim damga) | H04 | süreç denetimi | PowerShell `Select -First` boru hattını kesti | tur2-h04-v2 dumandan | 2 denetim koşumu (aşama 1) |
| 2026-10-18 21:34 | tur2 aşama-2 İHLAL: v5 kal AG 47/50 = 0.94 > 0.938 | H05 | sızıntı denetimi + Wilson GA [0.84, 0.98] | n=50 örneklem gürültüsü; arıza yok | eşik değişmedi; tur2-v2 = yalnız aşama 3 (deterministik, G3 fark 0). Tam val: 0.900 < 0.938 | yok |
```
Bütçe:
```
- Tur 2: tur2-fg duman ≈0.1 + tur2 (aşama 1–2) ≈1.2 + tur2-v2 5.13 (18453 s) + H04 ≈0 ≈ 6.4 CPU-sa (tahmin 5.3; v2 çok-jetonlu yol)
- Toplam: ≈ 18.9 / 40 CPU-sa · Tur: 2 / 8 · Kalan ≈ 21.1
- Durma: SF/hibrit kolu 2/2 (H02, H04); LLM kolu 1/2 (H05 Δ üretmez). Öneri: K5'e bütçe çıkışıyla geç (K5 testi ≈ 17.5 sa dahil sayılırsa 36.4/40)
```
