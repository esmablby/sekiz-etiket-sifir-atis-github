# Tahlil — K4 tur 1 (deney-tahlilci, mod 2)

*2026-10-18. Girdi: H01/H02/H03 kartları (ön-kayıtlı üst kısım; DEĞİŞTİRİLMEDİ), SIRALAMA.md, leaderboard(.md/.csv), lb_val_acc_*,
aşama-3 koşumları (`runs/*` config `asama=3`), `onbellek/llm0` (+manifest), hata-analizi.md, konu.md.
Bütün sayılar `scripts/tahlil_tur1.py` ile bağımsız yeniden hesaplandı → `sonuclar/tahlil-tur1-veri.json`.
Split: yalnız validation. Test dosyası açılmadı (U∩test manifestten okundu). Karar şefindir; aşağıdakiler öneridir.*

## 0. Özet karar tablosu

| Kart | Ebeveyn | val_acc_ort (n=5) | Δ vs ebeveyn | Kart kuralı | Kırmızı bayrak | **Öneri** |
|---|---|---|---|---|---|---|
| H01 kalibre LLM | baseline_llm0 0.6988 | 0.7920 ± 0.0032 | **+9.32** (5/5 > 0) | kill (i)(ii) tetiklenmedi; AG Δ ∈ [+25,+30] bandında (5/5 seed) → 5 denetim zorunlu | **(e) negatif kontrol BAŞARISIZ: +21.4 ≥ +20** | **İNCELE** (kart gereği TUT verilemez; teşhis: arıza yok, mekanizma iddiası daraltılmalı) |
| H02 hibrit | baseline_setfit 0.8436 | 0.8468 ± 0.0067 | +0.33 (p=0.61) | kill (ii) ort Δ ≤ +0.5 → **tetiklendi**; erken kol tetiklenmedi (doğru) | İNCELE(2) dil belirsizliği (seed-başı) | **ÖLDÜR** |
| H03 sıfır-etiket | baseline_setfit (birincil eksen: öğretmen 0.6988) | 0.8098 ± 0.0121 | öğretmene +11.09 (5/5); SF'ye −3.38 (p_t=0.039) | kill (i)(ii) tetiklenmedi | **İNCELE(2): AG öğretmene +29.7 > +28 (5/5 seed)** | **İNCELE → teşhis arıza bulmadı; şef onayıyla TUT (öğretmen ekseninde)** |

Kırmızı bayrak sayısı: **4** (H01-e, H03-AG, H02 İNCELE(2) yorum belirsizliği, leaderboard p-değeri yaklaşığı) + 1 ileriye dönük (A9 etiket bütçesi).

---

## 1. Seed-eşli Δ tabloları (puan; val)

### 1a. SetFit eşleşmesi (Δ_k = varyant_k − baseline_setfit_k; aynı `fewshot_8_seed{k}`)

| Varyant | Metrik | s0 | s1 | s2 | s3 | s4 | ort Δ | p (eşl. t, kesin) | Wilcoxon p | +/− |
|---|---|---|---|---|---|---|---|---|---|---|
| H02 | ort | +1.30 | +0.68 | −1.16 | +1.80 | −0.98 | **+0.33** | 0.614 | 0.625 | 3/2 |
| H02 | sst2 | +7.0 | −1.2 | −1.0 | −1.0 | −2.8 | +0.20 | 0.914 | 0.563 | 1/4 |
| H02 | cr | 0.0 | +1.3 | −2.7 | −2.0 | −0.3 | −0.73 | 0.365 | 0.375 | 1/3 |
| H02 | trec | −2.8 | −2.8 | −0.2 | +3.2 | −2.2 | −0.96 | 0.449 | 0.563 | 1/4 |
| H02 | agnews | +1.0 | +5.4 | −0.8 | +7.0 | +1.4 | +2.80 | 0.127 | 0.125 | 4/1 |
| H03 | ort | −1.1 | −2.7 | −4.4 | −1.5 | −7.2 | **−3.38** | **0.039** | 0.0625 (n=5 tabanı) | 0/5 |
| H03 | sst2 | +9.0 | −4.4 | −0.8 | −0.2 | −3.8 | −0.04 | 0.988 | 0.625 | 1/4 |
| H03 | cr | −0.7 | +1.3 | 0.0 | +1.0 | −6.6 | −1.00 | 0.531 | 1.0 | 2/2 |
| H03 | trec | −13.8 | −14.6 | −16.0 | −11.8 | −17.2 | −14.68 | <0.001 | 0.0625 | 0/5 |
| H03 | agnews | +1.0 | +7.0 | −0.8 | +5.0 | −1.2 | +2.20 | 0.247 | 0.438 | 3/2 |
| H01 (bilgi) | ort | −4.0 | −3.9 | −6.3 | −3.9 | −7.6 | −5.15 | 0.003 | 0.0625 | 0/5 |
| H01 (bilgi) | agnews | −0.8 | +4.8 | −1.6 | +3.6 | −2.0 | +0.80 | 0.602 | 0.813 | 2/3 |

(H01'in SF ile "seed" eşleşmesi yapaydır — H01'de k = U alt kümesi, SF'de k = gold örneklem; yalnız bilgi.)

### 1b. Öğretmen/ebeveyn LLM0'a göre (sabit, deterministik 0.69883; set: SST-2 .778, CR .8073, TREC .638, AG .572)

| Varyant | sst2 | cr | trec | agnews | ort |
|---|---|---|---|---|---|
| H01 (k=0..4) | +8.2 / +8.4 / +8.2 / +8.2 / +8.0 | +0.7 / +2.3 / +2.3 / +2.0 / +1.3 | +0.4 / −1.8 / −0.6 / −0.8 / −1.8 | +28.0 / +27.8 / +29.0 / +28.6 / +28.0 | **+9.32** |
| H03 (k=0..4) | +11.8 / +7.2 / +10.2 / +9.4 / +9.2 | +8.0 / +8.3 / +8.6 / +8.0 / +2.0 | −0.8 / −3.8 / −2.0 / +0.2 / −2.8 | +29.8 / +30.0 / +29.8 / +30.0 / +28.8 | **+11.09** |

H01 için doğru belirsizlik ölçüsü örnek düzeyidir (LLM deterministik; k-varyansı yalnız önsel kestirim gürültüsü). **McNemar (exact, H01_k vs ham):**
SST-2 41–42 kazanç / 0 kayıp (p<2e-12, 5/5); AG 148–154 / 9 (p<1e-32, 5/5); CR 3–9 / 1–2 (p=0.065–0.63, **anlamlı değil**);
TREC 34–37 / 35–46 (p=0.36–0.91; **net sıfır, yüksek çalkantı**).

### 1c. Leaderboard p-değeri uyarısı (kırmızı bayrak, düşük önem)
`leaderboard.md`'deki p'ler, scipy'siz yorumlayıcıda `_t_cdf_yaklasik` normal yaklaşımıyla üretilmiş (df=4'te doğru değil):
H03 vs SF **0.0526 (lb) → 0.039 (kesin)**; H01 vs SF 0.0147 → 0.0026; H02 0.615 → 0.614. H03'te 0.05 eşiğinin hangi tarafında
olduğu değişiyor. Öneri: leaderboard'u venv Python'uyla (scipy var) yeniden üretmek; makaleye kesin p + Wilcoxon (n=5 tabanı
0.0625) birlikte girmeli.

---

## 2. H01 — LLM sınıf-önsel kalibrasyonu

**Ölçüm.** 0.7920 ± 0.0032, Δ +9.32 (beklenen +4…+12 ✓). Set: SST-2 +8.2 (bkl. +3…+12 ✓), CR +1.7 (0…+6 ✓), TREC −0.9 (−4…+8 ✓),
AG +28.3 (+12…+29 ✓, üst uca yakın). Şefin ilk okuması doğrulandı.
**Kill:** (i) +9.32 > +1.0 → yok; (ii) ≤0 olan alt küme 0/5 → yok; (iii) önbellek uyumu 1.000 → yok.
**İNCELE eşikleri:** set Δ > +30 yok (maks AG +29.0); ort Δ > +15 yok; > 0.894 yok; KIRMIZI tavan aşımı yok (AG 0.862 maks < 0.938).
**Eşiğe-yakın protokolü:** AG Δ 5/5 alt kümede [+25, +30] bandında → beş denetim zorunlu:

| Denetim | Nasıl yapıldı | Sonuç |
|---|---|---|
| (a) gold erişimi | Statik: `kalibre.py`'de `["label"]` yalnız 1 satır (`gold = …` metrik bloğu, tahminlerden sonra); `_gold` yalnız denetim sayacı/yorumda. Çalışma-anı: 5 koşumun `dosya_erisim.json`'ında gold=0, test=0; metrics `denetim_gold_dosya_erisim`=0 | **GEÇTİ** |
| (b) U∩val, U∩test | U∩val metin-normalize yeniden sayım: 4 set 0; U∩fewshot 0; U∩test manifest `son_durum` 0 (test açılmadı) | **GEÇTİ** |
| (c) önbellek = ebeveyn | Önbellek val argmax vs `baseline_llm0` preds (metin sırası eşit): 4 sette uyum 1.000; maks |Δp| 4.98e-7–5.0e-7 (< 1e-5; 6-hane yuvarlama tabanı). H01 doğrulukları önbellekten bağımsız yeniden hesaplandı, metrics.json ile birebir | **GEÇTİ** |
| (d) içerik-serbest aynı yön | AG: 0.632 (**+6.0**) — aynı yön (U400 +28.3). SST-2 +8.8, CR +7.3, TREC −1.4 (U ile aynı işaret, 4/4) | **GEÇTİ** (büyüklük çok küçük) |
| (e) negatif kontrol | AG önseli SST-2 U'sundan (400 metin, AG prompt'uyla puanlanmış): 0.786 → **Δ +21.4 ≥ +20** | **BAŞARISIZ → İNCELE** (kart metni) |

**(e) teşhisi** (yalnız tanı, seçim yok; hepsi önbellek son-işlemi):
- *Sızıntı/arıza yok:* b_neg yalnız SST-2 metinlerinden gelir; AG etiket bilgisi taşıyamaz. Permütasyon kontrolü: b_U0'ın 23 yanlış
  sınıf-eşlemesi medyan 0.530 (< ham 0.572); kazancı koruyan tek eşleme, değerleri neredeyse eşit Business↔Sci/Tech takası.
- *Asıl neden — baskın, alan-bağımsız etiket-jetonu önseli:* merkezlenmiş önsel (World, Sports, Business, Sci/Tech): U0 [+4.52, −4.28, −0.21, −0.03],
  negSST2 [+5.25, −3.46, −2.52, +0.73], içerik-serbest [+10.7, −6.0, −3.4, −1.3], val-transdüktif [+4.58, −4.35, −0.10, −0.13].
  Model film yorumlarının 377/400'ünü "World" etiketliyor. Önselin ana bileşeni (World↑/Sports↓) girdiden bağımsız. **Yalnız
  World bileşenini çıkaran tek-skaler ofset tek başına 0.820 (+24.8)** veriyor. Bu yüzden *herhangi bir doğal metin* AG kazancının
  ~%75'ini geri kazandırıyor.
- *Alan-içi U'nun katkısı gerçek ama küçük:* U0 vs neg: 0.852 vs 0.786 (+6.6). Fark Business/Sci/Tech sınırında: neg Sci/Tech recall
  0.312, U0 0.680. Ölçek taraması: U0 α∈[0.75, 1.5] platosu (0.822–0.862); neg α=0.5'te tepe yapıyor (0.774), α=1'de düşüyor.
- *U önseli = val'in kendi önseli:* transdüktif val önseli 0.850 ≈ U0 0.852 → U'dan özel bilgi gelmiyor, önsel doğru kestiriliyor.
- *İçerik-serbest neden zayıf:* World ofsetini 2.4× abartıyor → World recall 0.032.

**Yorum.** Kartın (e) gerekçesi ("≥ +20 → etki önsel düzeltmesinden değil başka bir şeyden") bu veride yanlışlandı. Etki önsel
düzeltmesinden geliyor, ama önsel **alana özgü değil, prompt/etiket-jetonuna özgü**. Kartın varsaydığı ayırt edici güç negatif
kontrolde yoktu. Arıza (sızıntı/metrik/önbellek) bulunmadı. Çıpa ilkesi gereği eşik geriye dönük gevşetilmez: kart "TUT ancak beş
denetimin hepsi geçerse" diyor → **tur-1 kararı İNCELE, TUT değil.**

**Şefe seçenekler (karar şefin):**
- **(A) Önerilen.** H01'i "İNCELE-teşhisli (arıza yok)" olarak kaydet. Ölçümü (+9.32) raporla, mekanizma iddiasını daralt (aşağıda S/D/I).
  Tur 2'de kalibre LLM'i kullanacak kartlar (router, kalibre öğretmen), LLM bileşenini **kendi ön-kaydında** "LLM0 + U400 log-ofset
  (H01 tahmin edicisi, (e) başarısız)" olarak beyan etsin. H01 TUT'u ön-koşul sayılmasın; bu durum makalede açıkça yazılsın.
- (B) Açık bir H01b kartı aç (yeni mekanizma: alan-bağımsız etiket-jetonu önseli; doğru kurulmuş negatif kontrol, ör. permütasyon ya da
  rastgele-yönlü ofset). Ancak sonuç zaten görüldü (M1). H01b doğrulayıcı değil, keşifsel kalır → ek değeri düşük.
- TUT'a çevirmek (e'yi yok saymak) **önerilmez** (çıpa ilkesi).

**İkincil metrikler / ödünleşim.** ECE: AG 0.316→0.052, SST-2 0.200→0.113, CR 0.167→0.153, **TREC 0.213→0.221 (kötüleşme)**.
TV: AG 0.362→0.050, SST-2 0.222→0.140, **TREC 0.132→0.189 (kötüleşme)**. Neden: abbreviation U'da nadir (ham argmax 21/2000) →
b_abbr düşük → ofset abbreviation'ı şişiriyor (H01 s0: desc→abbr 14, ent→abbr 15; ham'da 1/0). Önceden kayıtlı ablasyonlar (yeniden
seçim YOK): aritmetik ortalama (A1) 0.729 (AG 0.680) — log-ortalamanın gerisinde; içerik-serbest (A2) 0.751; U-boyu (A3) U10 0.767±0.024,
U50 0.786, U100 0.792, U400 0.792, U2000 0.793 → küçük modelde ≈50–100 örnek yetiyor, 10 örnek 2.5 puan geride (BC §5.3'ün "≈10 yeter" iddiası
burada tam tutmuyor). **M1 hatırlatması:** log-uzayı tahmin edicisi val tanısından etkilendi. Kart bunu beyan ediyor, A1 bu yüzden ablasyon olarak raporlanmalı.

**Öğrenilen.** Qwen2.5-1.5B'nin AG hatasının büyük kısmı girdiden bağımsız bir "World" jeton önseli. Bu önseli düzeltmek, sıfır-atış
LLM'i AG'de SetFit-8 ile ayırt edilemez kılıyor (0.855 vs 0.847, p=0.60). TREC'te önsel düzeltmesi hatayı yalnız yer değiştiriyor.

---

## 3. H02 — Hibrit (8 gold + 8 sahte/sınıf)

**Ölçüm.** 0.8468 ± 0.0067; Δ +0.33 (beklenen +0.5…+2.5 → altında); p_t=0.614, Wilcoxon 0.625; 3/2 işaret.
**Erken-öldürme kolu (i):** s0–s2 Δ_k = **+1.30, +0.68, −1.16** → üçü de negatif değil → **tetiklenmemesi doğru**. Şefin elle
denetleyemediği kol veriyle doğrulandı; s3–s4'ün koşulması kart kuralına uygundu.
**Kill (ii):** n=5 ort Δ +0.33 ≤ +0.5 → **ÖLDÜR (tetiklendi).** (iii) süre oranı 1.81–1.94× (< 3×) → yok.
**İNCELE:** (1) ort Δ > +5 yok; (3) AG > 0.900 yok (maks 0.892); KIRMIZI yok. **(2) "herhangi bir sette Δ > +6":** set ortalamasıyla
okunursa tetiklenmiyor (SST-2 +0.2, AG +2.8). Seed-başı okunursa SST-2 s0 +7.0 ve AG s3 +7.0 tetikliyor. SST-2 s0 artışı kartın
öngördüğü mekanizma (SF s0 0.806 düzelmesi). Sızıntı denetimleri temiz: P_k∩val=0 (assert), gold/test erişimi 0 (5/5), P_k
H03 ile sha-eşit (20/20). Karar ÖLDÜR olduğundan sonucu değiştirmiyor. **Not:** gelecek kartlarda "set Δ" eşiğinin ort mu seed-başı mı
olduğu yazılmalı.
**Seed std (ikincil).** 0.0166 → 0.0067. **Bu kartta ön-kayıtlı** ("Seed std'si 0.017'den ≤ 0.012'ye düşer", Beklenen etki
satırı), yani keşifsel değil. Yönü ve büyüklüğü karşılandı. Ancak n=5'te zayıf: F oranı 0.16, tek yönlü F p=0.052, Levene p=0.31.
s0 hariç tutulsa da SF std 0.0177'ye karşı H02 0.0076. Karar kuralında varyans istisnası yok → **ÖLDÜR'ü değiştirmez**; "D" olarak
raporlanır.
**Ödünleşim.** Eğitim süresi 1.86× (bedel); TREC'te human→entities karışıklığı SF'de 52, H02'de 124 (5 seed toplamı; gürültülü entities sahte etiketleri, §5).
**Öğrenilen.** Sınıf-dengeli, en emin 8 LLM etiketi/sınıf, 8 gold'un üstüne ortalama doğruluk eklemiyor. Kazancın tamamı AG'de
(+2.8, 4/5, p=0.13, keşifsel), TREC/CR'de hafif kayıp. Etkisi doğruluktan çok seed varyansında görülüyor (D).

---

## 4. H03 — Sıfır-etiket SetFit (yalnız P_k)

**Ölçüm.** 0.8098 ± 0.0121; öğretmene **+11.09** (beklenen +6…+13 ✓; 5/5 seed > +9.5); SF'ye −3.38 (beklenen −8…−1.5 ✓; 0/5 pozitif;
p_t=0.039, Wilcoxon 0.0625). Set (öğretmene): SST-2 +9.6 ✓, CR +7.0 ✓, TREC −1.8 ✓, **AG +29.7 (beklenen +15…+28, üstünde)**.
SF'ye göre TREC −14.7 (beklenen −8…−15 ✓).
**Kill:** (i) s0–s2 değerleri 0.821/0.803/0.815, hepsi > 0.709 → yok; (ii) +11.09 > +1.0 → yok.
**İNCELE:** (1) SF'ye > +2 yok. **(2) AG öğretmene Δ > +28 → TETİKLENDİ** (ort +29.7; seed-başı 28.8–30.0, 5/5). KIRMIZI yok (AG maks 0.872 < 0.938).

**İNCELE teşhisi.** Kartta bu tetik için yazılı denetim listesi yok. Ajan kuralı (sızıntı/split/metrik/mekanizma) uygulandı:

| Denetim | Sonuç |
|---|---|
| P_k ∩ val (metin, normalize) | 0 (pseudo_sec assert + meta, 4 set × 5 seed) |
| P_k ~ val yakın-kopya (kelime Jaccard) | AG maks 0.235, SST-2 0.444, CR 0.429, TREC 0.750; ≥0.8 olan **0** |
| gold/test dosya erişimi (eğitim süreci) | 0/0 (5/5 koşum; metrics + dosya_erisim.json) |
| P_k etiket dağılımı | Her seed, her set tam dengeli (AG 8/8/8/8) |
| P_k saflığı (pseudo_denetim, analiz-yalnız) | AG 0.9625 (Business 0.85: 6/40 sahte-Business aslında Sci/Tech); SST-2/CR 1.00; TREC 0.871 |
| Öğrenci tahmin dağılımı (AG) | TV 0.064–0.088 (öğretmen 0.362); tahmin sayıları ≈[134,131,145,89] / 500 |
| Sınıf recall (AG): öğretmen ham → H01 → H03 → SF | World .976→.912→.925→.891 · **Sports .336→.965→.978→.981** · Business .48→.846→.902→.795 · Sci/Tech .496→.696→.670→.720 |
| Öğretmenin 214 AG hatasında öğrencinin doğruluğu | 0.765 |
| **Mekanizma testi:** H03 − H01 (AG, eğitimsiz önsel düzeltmesi) | +1.8 / +2.2 / +0.8 / +1.4 / +0.8 → ort **+1.4** (5/5 > 0) |

**Yorum.** AG'deki +29.7'nin ≈ +28.3'ü eğitimsiz önsel düzeltmesiyle (H01) yeniden üretilebiliyor. Bu, "sınıf-dengeli seçim
öğretmen önselini siler" mekanizmasını nicel olarak destekliyor. Damıtmanın kendi katkısı ≈ +1.4 (küçük ama 5/5 tutarlı). Eşik
(+28 = Gera'nın en yüksek kazancının 2×'i), öğretmenin AG ham doğruluğu (0.572, World tahmin oranı 0.61) literatür öğretmenlerinden
çok daha önsel-bozuk olduğu için aşıldı. Gold-8 SF de öğretmene +27.5 uzaklıkta. Değer, sağlıklı bir sınıflandırıcının bozuk bir
öğretmene uzaklığıdır, "görülmemiş" bir başarım değildir. Sızıntı, split ya da metrik arızası bulunmadı.
**Öneri:** İNCELE teşhisle kapatılabilir → **TUT (öğretmen ekseninde; SF kolunu ilerletmez)**, şef onayıyla. Raporlarken AG kazancı
"önsel silme" olarak yazılmalı, "damıtma" olarak değil.
**Öğrenilen.** 0 insan etiketiyle 1.5B öğretmenden damıtılan SetFit, öğretmeni 4 setin 3'ünde belirgin geçiyor ama 8 gold etiketi
ortalamada 3.4 puan geride kalıyor. Farkın tamamı TREC'ten geliyor (TREC katkısı −3.67; diğer üç setin toplam katkısı +0.29;
SST-2/CR/AG'de SF'den ayırt edilemiyor: sırasıyla p=0.99/0.53/0.25).

---

## 5. TREC — neden bütün LLM-türevi varyantlar düşük?

| | desc | ent | abbr | hum | num | loc | acc |
|---|---|---|---|---|---|---|---|
| gold n | 107 | 116 | 8 | 113 | 80 | 76 | |
| recall LLM0 (ham) | .813 | **.405** | .875 | .602 | .625 | .789 | .638 |
| recall H01 s0 | .682 | **.284** | .875 | .575 | .938 | .895 | .642 |
| recall H03 (5 seed) | **.398** | .721 | .750 | .715 | .658 | .582 | .620 |
| recall SF (5 seed) | .609 | .678 | .800 | .807 | .895 | .924 | .766 |

1. **Öğretmenin hatası anlamsal, önsel değil.** LLM0'da entities→description 58 (%50), human→entities 40. Bunlar sınıf-ofsetiyle
   düzelmeyen karışıklıklar. H01 hatayı yalnız taşıyor: McNemar 34–37 kazanç / 35–46 kayıp. Numeric/location düzeliyor (abbr şişiyor),
   entities daha da kötüleşiyor. Bu bulgu hata-analizi zayıflık 5 ve kart öngörüsüyle uyumlu.
2. **Verbalizer uyumu en zayıf:** etiket kütlesi 0.906 (diğer setler ≥ 0.995). "entity" jetonu modelin cevap dağılımıyla örtüşmüyor.
3. **Sahte etiket gürültüsü öğrenciye geçiyor** (U gold ile analiz-yalnız; 5 seed toplam 40/sınıf): sahte-*entities* = 24 ent + 9 hum +
   6 desc + 1 loc (saflık **0.60**); sahte-*abbreviation* = 25 abbr + 14 ent (**0.625**; U'da ham argmax'ı abbr olan yalnız 21 aday var,
   havuz 16 ile sınırlı). Diğer 4 sınıf 1.00. Sonuç: öğrenci "entities"i çöp sınıfa çeviriyor. H03'te desc→ent 164, hum→ent 151,
   loc→ent 147, num→ent 65; desc recall 0.398. Aynı iz H02'de de var (hum→ent 124, SF'de 52).
4. Öğrencinin TREC'i (0.620), öğretmenin TREC'ini (0.638) geçemiyor. Gürültülü 2 sınıf, 6 sınıfın prototip geometrisini bozuyor.
→ TREC, "LLM yolu" için yapısal zayıf nokta. Router (A13) ve prompt/verbalizer duyarlılığı (A12) bu kütleyi doğrudan hedefliyor.

---

## 6. S / D / I

**S — savunulabilir (val, n=5, ön-kayıtlı kural):**
- Log-uzayı sınıf-ofseti, sıfır-atış Qwen2.5-1.5B'yi ortalama +9.3 puan iyileştiriyor. Kazanç SST-2 (+8.2) ve AG'de (+28.3) yoğun ve
  örnek düzeyinde anlamlı (McNemar p<1e-11, 5/5). TREC'te etki yok (net 0), CR'de anlamlı değil.
- Kalibre LLM, AG'de SetFit-8 ile ayırt edilemiyor (+0.8, p=0.60); ortalamada SetFit-8'in 5.2 puan gerisinde (0/5).
- Hibrit (8 gold + 8 LLM sahte/sınıf) SetFit-8'i iyileştirmiyor (+0.33, p=0.61) → ÖLDÜR.
- 0 etiketli öğrenci öğretmeni +11.1 geçiyor (5/5), SetFit-8'in −3.4 gerisinde (0/5; p_t=0.039).
- TREC'te bütün LLM-türevi yollar SF'nin 13.8–14.7 puan gerisinde.

**D — dikkat (yorum ya da istatistik sınırlı):**
- H01 mekanizması: kazanç önsel düzeltmesi, ama baskın bileşen **alan-bağımsız etiket-jetonu önseli**. Ön-kayıtlı negatif kontrol
  başarısız (+21.4). İddia "etiketsiz doğal metinden kestirilen sınıf-ofseti" düzeyinde tutulmalı.
- H01 log-ortalama tahmin edicisi val tanısından etkilendi (M1 beyanı) → A1 aritmetik (0.729) yanında raporlanmalı.
- H02 seed std düşüşü (ön-kayıtlı ikincil beklenti; F p=0.052, Levene 0.31).
- H02 AG +2.8 (4/5, p=0.13), H03−H01 AG +1.4 (5/5): keşifsel.
- İçerik-serbest önsel SST-2/CR'de U'dan iyi (SST-2 0.866 vs 0.860; CR 0.880 vs 0.825) — keşifsel, yeniden seçim için KULLANILMAZ.
- Leaderboard p'leri yaklaşık; kesin değerler bu dosyada.

**I — iddia edilemez:**
- "H01 kazancı alan-içi U önselinden geliyor / U gerekli" (negatif kontrol çelişiyor).
- "LLM sahte etiketleri SetFit'i iyileştirir" (H02).
- "0 etiket ≈ 8 etiket" (ortalamada değil; yalnız SST-2/CR/AG'de ayırt edilemez, TREC'te değil).
- "H03'ün AG kazancı damıtmadan geliyor" (≈%95'i önsel silme).
- Test başarımına dair her şey (test kilitli, açılmadı).

---

## 7. Kol bazında durma kuralı (konu.md netleştirmesi)

| Kol | Zincirin en iyi TUT'u | Tur 1 en iyi aday | Δ | Ardışık Δ<0.5 sayacı |
|---|---|---|---|---|
| SetFit/hibrit (ebeveyn zinciri baseline_setfit) | baseline_setfit 0.8436 | H02 (ÖLDÜR, +0.33); H03 (−3.38) | < 0.5 | **1/2** |
| LLM (ebeveyn zinciri baseline_llm0) | baseline_llm0 0.6988 | H01 +9.32 (İNCELE) | ≥ 0.5 (ölçülen) | **0/2** (H01 İNCELE olarak kalsa da ölçülen Δ ≥ 0.5; şef "yalnız TUT sayılır" derse 1/2) |

K5 koşulu "her iki kolda ardışık 2 tur Δ<0.5" → **karşılanmadı, en erken tur 3 sonrası.** Bütçe: 12.5 CPU-sa harcandı (alt1 5.6 +
tur1 6.9; SIRALAMA tahmini 13.1), kalan ≈ 27.5 sa / 7 tur. Durma kuralına yakın olan kol SF kolu.

---

## 8. Tur 2 önerileri (SIRALAMA adayları; kart değil, öncelik sırasıyla)

1. **A13 router (karar kuralı) — ÖNERİLİR, 1. öncelik.** Oracle tavanı (SF_k ya da H01_k doğruysa): **0.917** vs SF 0.844 → +7.4
   (set: SST-2 .945, CR .951, TREC .852, AG .922). Yalnız tavan; eşik ya da seçim yapılmadı. Tamamlayıcılık AG ve SST-2'de büyük. H01
   kalibrasyonu (ECE AG 0.05) router'ın ön-koşulunu sağlıyor. Hata-analizi'ne göre kalibresiz router ≤ +0.5. Eşik val'de seçilmemeli:
   2-kat çapraz-uydurma ya da U üzerinde etiketsiz kural (SF'nin U skorları gerekir; checkpoint varsa 5 seed × 4 set ≈ 0.5 sa, yoksa
   yeniden eğitim ≈ 2 sa). **Maliyet ≈ 0.1–0.5 CPU-sa.** Kartta LLM bileşeninin statüsü (H01 İNCELE, §2-A) beyan edilmeli; ebeveyn
   baseline_setfit, tek değişken "düşük güvenli örnekleri kalibre LLM'e yönlendir". Yanlış-seçim analizi zorunlu.
2. **A12 prompt/verbalizer duyarlılığı — ÖNERİLİR, 2. öncelik.** LLM kolunun en büyük açık riski (hakem itirazı) ve TREC'in yapısal
   sorunu (etiket kütlesi 0.906, "entity" karışıklığı). Seçim değil dağılım raporu (Perez 2021). 3 şablon/verbalizer × val (≈51 dk) +
   kalibrasyon için U400 × 4 set (≈45 dk) ≈ **4.5–5 CPU-sa**. Bütçe sıkışırsa yalnız val ve 2 şablon ≈ 1.7 sa (kalibrasyon için
   içerik-serbest önsel kullanılabilir ama AG'de zayıf, §2).
3. **Kalibre öğretmenli sahte etiket (H03-kalib) — DÜŞÜK öncelik.** H02 öldü, hibrit sürümü önerilmez. H03'te sınıf-dengeli seçim önseli
   zaten nötrlüyor (§4): kalibrasyon yalnız sınıf-içi marj sıralamasını değiştirir. Hedeflenebilecek kütle TREC entities/abbr saflığı
   (0.60/0.625) ve AG Business (0.85), ancak bunların kaynağı anlamsal karışıklık, önsel değil → beklenen kazanç küçük. Maliyet ≈
   2.2–2.8 sa. Uyarı: saflığı U gold'la ön-tarayıp karar vermek H03'ün "sıfır etiket" iddiasını kirletir; yapılacaksa yalnız
   etiketsiz ölçütle.
4. **A9 5-seed oy — ŞU HÂLİYLE REDDEDİLMELİ (kırmızı bayrak).** `fewshot_8_seed{0..4}` örneklemleri ayrık: birleşimleri 80/80/228/160
   örnek (seed başına 16/16/48/32 → tam 5×). 5 seed'in oyu sınıf başına **40 gold etiket** kullanıyor ve konunun "8 etiket" önermesini
   bozuyor. Geçerli biçimi aynı 8 örnekle 5 farklı başlatma seed'i, maliyeti ≈ 5 × 0.4 sa × 5 örneklem ≈ 10 sa → bütçeye göre önerilmez.
   İstenirse "40 etiket referans çizgisi" olarak ayrı etiketlenip karar kuralına girmeden raporlanabilir (≈0 CPU, mevcut preds).

**Önerilen tur 2 paketi:** A13 router (≈0.5 sa) + A12 (≈2–5 sa) → ≈3–5.5 CPU-sa. Kalan ≈22–24.5 sa / 6 tur. Router SF kolunda ≥ +0.5
verirse SF kolu sayacı sıfırlanır. Vermezse ve LLM kolunda da tur 2 Δ < 0.5 olursa (A12 bir dağılım raporu olduğundan kazanç
beklenmiyor), SF kolu tur 2 sonunda 2/2'ye ulaşır. K5 için LLM kolunun da 2/2 olması gerekir → en erken tur 3.

## 9. Şefe açık maddeler
- H01: §2 seçenek (A)/(B) kararı; karar `orkestrasyon_durumu.md` kapı tablosuna yazılmalı.
- H03: İNCELE teşhisle kapatılsın mı (öneri: evet → TUT, öğretmen ekseni)?
- Kartların "Sonuç" bölümleri boş. Şef kararından sonra koşum id'leri, ölçüm ve "öğrenilen" cümleleri (yukarıda hazır) yazılmalı.
  Kart üst kısımlarına dokunulmadı.
- leaderboard.py venv Python'uyla yeniden koşturulmalı (kesin p).
