# Hata Analizi — K3.5 (deney-tahlilci, mod 1)

*2026-10-18 · Girdi: yalnız `asama: 3` koşumları — `baseline_setfit` s0–s4 (`20261018-031643`, `-034512`, `-040929`,
`-043535`, `-045821`) ve `baseline_llm0` s0 (`20261018-052349`). Tüm sayılar validation üzerinde. Test dosyalarına
bakılmadı.*
*Betik: `scripts/hata_analizi.py` (`$PY scripts/hata_analizi.py`). Ham kırılım: `sonuclar/hata-kirilim.csv` (305 satır,
uzun biçim: set · kırılım · grup · metrik · setfit_ort · setfit_std · llm · n · not). Bu dosyadaki her sayı betiğin çıktısından
alındı. K5'te kazanan varyant için aynı betik `--a-varyant/--b-varyant` ile koşar ve "önce/sonra" karşılaştırması verir.*

Kısaltmalar: SF = SetFit (5 seed ort ± std), LLM = Qwen2.5-1.5B sıfır-atış prompt v1 (tek koşum).

---

## 1. Set × sınıf: recall, tahmin oranı, karışıklık

| Set | Sınıf (n) | SF recall | LLM recall | SF tahmin oranı | LLM tahmin oranı | gerçek oran |
|---|---|---|---|---|---|---|
| SST-2 (SF 0.874±0.040 · LLM 0.778) | negative (239) | 0.908±0.047 | **1.000** | 0.516 | **0.700** | 0.478 |
| | positive (261) | 0.843±0.106 | **0.575** | 0.484 | 0.300 | 0.522 |
| CR (SF 0.887±0.009 · LLM 0.807) | negative (108) | 0.822±0.099 | 0.981 | 0.344 | **0.538** | 0.359 |
| | positive (193) | 0.923±0.057 | **0.710** | 0.656 | 0.462 | 0.641 |
| TREC (SF 0.766±0.015 · LLM 0.638) | description (107) | 0.609±0.037 | 0.813 | 0.174 | **0.336** | 0.214 |
| | entities (116) | 0.678±0.062 | **0.405** | 0.224 | 0.204 | 0.232 |
| | abbreviation (8) | 0.800±0.168 | 0.875 | **0.058** | 0.016 | 0.016 |
| | human (113) | 0.807±0.044 | 0.602 | 0.203 | 0.172 | 0.226 |
| | numeric (80) | 0.895±0.104 | 0.625 | 0.152 | 0.110 | 0.160 |
| | location (76) | 0.924±0.031 | 0.789 | 0.190 | 0.162 | 0.152 |
| AG News (SF 0.847±0.033 · LLM 0.572) | World (125) | 0.891±0.047 | **0.976** | 0.264 | **0.612** | 0.250 |
| | Sports (125) | 0.981±0.009 | **0.336** | 0.263 | 0.086 | 0.250 |
| | Business (125) | 0.795±0.118 | 0.480 | 0.254 | 0.158 | 0.250 |
| | Sci/Tech (125) | 0.720±0.112 | 0.496 | 0.218 | 0.144 | 0.250 |

**En çok karışan çiftler (yönlü: gerçek → tahmin; hata payı içindeki oranı):**

| Set | LLM | SF (5 seed ort.) |
|---|---|---|
| SST-2 | positive→negative 111 (%100 of errors; ters yönde 0) | positive→negative 41.0 (%65), negative→positive 22.0 (%35) |
| CR | positive→negative 56 (%97); negative→positive 2 | negative→positive 19.2 (%56), positive→negative 14.8 (%44) |
| TREC | entities→description 58 (%32), human→entities 40 (%22), numeric→location 16 (%9) | entities→description 18.0 (%15), description→entities 16.8 (%14), **description→abbreviation 16.6 (%14)** |
| AG News | Sports→World 83 (%39), Business→World 55 (%26), Sci/Tech→World 46 (%21) | Sci/Tech→Business 19.8 (%26), Business→Sci/Tech 16.8 (%22), Sci/Tech→World 12.0 (%16) |

Okuma: LLM hataları **tek yönlü**. İkili setlerde hataların neredeyse tamamı "negative" yönüne, AG News'te hataların %86'sı
"World" yönüne gidiyor (83+55+46 = 184 / 214 hata). Bu bir etiket-önsel (prior) yanlılığı imzası. SF hataları ise
simetrik ve anlamsal olarak komşu sınıflar arasında: Business↔Sci/Tech, description↔entities. TREC'te SF'nin
description→abbreviation hatası (seed başına 16.6 örnek) dikkat çekiyor: SF abbreviation'ı gerçek oranın 3.6 katı
sıklıkta tahmin ediyor (0.058'e karşı 0.016) ve bu sınıftaki precision'ı 0.237'de kalıyor.

## 2. LLM etiket yanlılığı ve önsel düzeltmesi (yalnız TANI)

Tahmin dağılımının gerçek dağılıma toplam-varyasyon (TV) mesafesi: LLM için SST-2 0.222 · CR 0.179 · TREC 0.132 ·
AG 0.362, SF için 0.054 · 0.061 · 0.096 · 0.069 (seed ortalaması).

- **AG News, çoğunluk tahmini 0.612 = "World".** LLM'in ortalama skor vektörü World 0.605 / Sports 0.094 / Business 0.166 /
  Technology 0.134. "World" önseli Sports recall'unu 0.336'ya düşürüyor: 125 Sports örneğinin 83'ü World olarak tahmin ediliyor.
- **TREC.** Hiç tahmin edilmeyen sınıf yok. En az tahmin edilenler abbreviation (0.016, gerçek oranla aynı) ve numeric
  (0.110, gerçek 0.160). Fazla tahmin edilen sınıf description (0.336, gerçek 0.214). Ölçülen en büyük zayıflık
  entities recall'u (0.405): 58 entities örneği description'a, 40 human örneği entities'e kayıyor. Etiket jetonlarına
  düşen olasılık kütlesi TREC'te 0.906; diğer setlerde ≥0.995. Bu, TREC verbalizer'ının modelin yanıt dağılımıyla en zayıf
  uyuştuğu yeri gösteriyor.
- **SST-2/CR.** Ortalama skor negative 0.705 (SST-2) ve 0.531 (CR). Yine de LLM negative precision'ı 0.683/0.654,
  positive precision'ı 1.000/0.986. Yani LLM positive'i ancak çok emin olduğunda tahmin ediyor.

**Skor-önsel düzeltmesi.** Val skorlarından sınıf önseli tahmin edildi. Gold etiket kullanılmadı, yani yöntem transdüktif ve
etiketsiz. Sonuç ana bulgu değil, **hipotez sinyali**dir:

| Set | ham | ort-skor bölme (val-içi) | aynı, 2-kat CV (20 bölme) | log-ort çıkarma (val-içi) | log-ort, 2-kat CV | kırpma duyarlılığı (log, eps 1e-6…1e-12) |
|---|---|---|---|---|---|---|
| SST-2 | 0.778 | 0.792 (+1.4) | 0.792 (+1.4) | 0.854 (+7.6) | 0.854±0.002 (+7.6) | 0.854 (sabit) |
| CR | 0.807 | 0.811 (+0.3) | 0.811 (+0.4) | 0.831 (+2.3) | 0.831±0.004 (+2.3) | 0.831 (sabit) |
| TREC | 0.638 | 0.632 (−0.6) | 0.637 (−0.1) | 0.614 (−2.4) | 0.614±0.004 (−2.4) | 0.560–0.640 (**kararsız**) |
| AG News | 0.572 | 0.678 (+10.6) | 0.679 (+10.7) | **0.860 (+28.8)** | **0.857±0.006 (+28.5)** | 0.844–0.860 |

Yorum ve uyarılar:
- **Doğrusal uzaydaki ortalama-skor bölmesi** ("contextual calibration" W = diag(p̄)⁻¹ biçimi) zayıf kalıyor, çünkü LLM
  olasılıkları doymuş durumda. SST-2'de marjın çeyrek sınırları Q2 = [0.997, 1.000], Q3 = Q4 = [1.000, 1.000]. Doymuş
  olasılıkta bölme işlemi argmax'ı değiştirmiyor. **Log uzayında** ortalama çıkarmak çok daha etkili. AG News'te
  doğruluk SF düzeyine (0.847) ulaşıyor ve tahmin dağılımı 0.274 / 0.266 / 0.260 / 0.200'e dengeleniyor.
- AG +28.5 puanlık kazanç, çıpadaki en yüksek bildirilen değerin (Zhao 2021 Tablo 1, GPT-3 175B: AG +30.0) hemen altında.
  Kalibrasyon kolu için "görülmemiş kadar iyi" eşiği >30 puan (literatur-cipa.md §4, 3b). Gerçek koşumda bu eşiğe
  yaklaşılması bekleniyor, yani bir kart buradan çıkarsa sızıntı/protokol denetimi için hazırlıklı olunmalı.
- Sınırlılıklar: (i) preds dosyasındaki skorlar 6 haneye yuvarlanmış. Skorların TREC'te %17.9'u, AG'de %6.6'sı tam 0 ve
  log varyantı kırpma değerine duyarlı (TREC 0.560–0.640 aralığında oynuyor). Gerçek manipülasyon ham log-olasılıklarla
  koşulmalı. (ii) Önsel burada dengeli val üzerinden kestirildi (AG val sınıfları tam %25). Uygulamada önsel, içerikten
  bağımsız girdi ("N/A"; Zhao 2021) ya da `unlabeled_2000` üzerinden kestirilmeli. (iii) TREC'te düzeltme işe yaramıyor:
  oradaki hata önsel kaynaklı değil, anlamsal (entities↔description↔human).

## 3. SetFit seed varyansı ve örneklem içeriği

| Set | acc std (aralık) | Varyansı taşıyan sınıf (seed'ler arası recall std) | Kararsız örnek (0 < doğru seed < 5) | Hep yanlış |
|---|---|---|---|---|
| SST-2 | 0.040 (0.806–0.908) | positive 0.106 (negative 0.047) | 0.298 | 8 örn. |
| CR | 0.009 (0.877–0.894) | negative 0.099 (positive 0.057) | 0.213 | 8 |
| TREC | 0.015 (0.746–0.782) | abbreviation 0.168 (n=8), numeric 0.104 | 0.386 | 28 |
| AG News | 0.033 (0.802–0.878) | Business 0.118, Sci/Tech 0.112 | 0.322 | 15 |

- **SST-2'deki varyansın tamamına yakını seed0'dan geliyor.** Seed0'ın doğruluğu 0.806; positive recall'u 0.659 ve tahminlerinin
  0.64'ü negative. Diğer dört seed 0.874–0.908 aralığında. Yani varyans tek bir örneklemde oluşan karar-sınırı
  kaymasından (eşik/önsel) kaynaklanıyor.
- **AG News'te seed1 (0.802) ve seed3 (0.822) düşük.** Seed1 World'ü fazla tahmin ediyor (0.364) ve Sci/Tech recall'u
  0.656. Seed3 Business'ı fazla tahmin ediyor (0.348) ve Sci/Tech recall'u 0.560. Varyans Business/Sci/Tech sınırında.
- Örneklem içeriğiyle ilişkiye yalnız betimsel olarak bakılabildi (n=5, anlamlılık testi yok). Few-shot ortalama uzunluğu
  ile doğruluk arasındaki korelasyon SST-2'de +0.68 (seed0 kısa: 16.6 kelime; val ort. 19.7), CR'de −0.40, AG'de −0.45.
  Few-shot sınıf merkezinin val sınıf merkezine TF-IDF kosinüs benzerliği ile korelasyon SST-2'de +0.01, AG'de +0.13,
  TREC'te −0.75. **Tutarlı bir "temsil gücü" sinyali yok.** Seed varyansı, örneklem içeriğinin bu kaba özetleriyle
  açıklanamıyor ve daha çok tahmin-önseli kaymasında görülüyor (bkz. seed başına tahmin oranları, CSV `seed` satırları).
- Referans: 5 seed çoğunluk oyu doğruluğu SST-2 0.902 · CR 0.914 · TREC 0.808 · AG 0.884. Bu, SF ortalamasının
  +2.8 / +2.7 / +4.2 / +3.7 puan üstünde (A9 ensemble tavanı; 5× eğitim maliyetiyle).

## 4. Tamamlayıcılık, yönlendirme ve güven

| Set | LLM ✓, SF(çoğ.) ✗ | SF(çoğ.) ✓, LLM ✗ | ikisi ✗ | Oracle (seed başı) | Oracle − SF |
|---|---|---|---|---|---|
| SST-2 | 0.040 | 0.164 | 0.058 | 0.934±0.035 | +6.0 |
| CR | 0.053 | 0.159 | 0.033 | 0.950±0.030 | +6.3 |
| TREC | 0.080 | 0.238 | 0.124 | 0.876±0.014 | +11.0 |
| AG News | 0.034 | 0.340 | 0.088 | 0.902±0.031 | +5.5 |

**SF güveni düşükken LLM daha iyi mi? Hayır.** SF'nin kendi en düşük güven çeyreğinde (Q1) bile LLM daha kötü:
SST-2 0.682'ye karşı 0.709 (−2.7), CR 0.627'ye karşı 0.704 (−7.7), TREC 0.498'e karşı 0.501 (−0.3), AG 0.453'e karşı 0.630 (−17.8).
Sabit oranlı (val'de seçim yapılmadan) naif bir yönlendiricide, SF güveninin en düşük %10'luk dilimi LLM'e gönderiliyor.
Kazanç SST-2'de +0.3, TREC'te +0.5; CR'de −0.9, AG'de −1.1 puan. %30'a çıkıldığında bütün setlerde kazanç ≤0. Eşit ağırlıklı
olasılık ortalaması (SF+LLM)/2 ise SST-2'de −7.4, AG'de −12.3 puan kaybettiriyor; bunun nedeni LLM'in doymuş, aşırı emin
olasılıkları.

**Kalibrasyon (ECE, 10 kova):** SF 0.043 / 0.041 / 0.067 / 0.049, LLM 0.200 / 0.167 / 0.213 / 0.316 (SST-2 / CR / TREC / AG).
LLM'in ortalama güveni 0.85–0.98, doğruluğu ise 0.57–0.81.

**LLM marjı ile doğruluk:** En üst marj çeyreğinde LLM doğruluğu 0.954 / 0.961 / 0.912 / 0.904. AG'de Q1–Q3 0.416–0.496
aralığında, yani marj yalnız en üst çeyrekte bilgi taşıyor. Ancak en emin %25'lik dilim **tek sınıfa yığılıyor**:
SST-2'de %100 negative, CR'de %83 negative, AG'de %96 World.
**Sınıf-dengeli seçim** (her sınıf için o sınıfın LLM olasılığının en yüksek olduğu k val örneği) sahte-etiket doğruluğunu yüksek
tutuyor:

| Set | k=8/sınıf | k=16 | k=32 | En zayıf sınıf |
|---|---|---|---|---|
| SST-2 | 1.000 | 1.000 | 0.969 | negative 0.94 (k=32) |
| CR | 1.000 | 1.000 | 0.969 | negative 0.94 (k=32) |
| TREC | 0.854 | 0.792 | 0.750 | **entities 0.25 / 0.44 / 0.47**; abbreviation k≥16'da 0.44/0.22 (val'de yalnız 8 ABBR var, k=16'da üst sınır 0.50, k=32'de 0.25) |
| AG News | 0.938 | 0.953 | 0.930 | Business 0.84–0.88 |

(Sınıf içi sıralama sütun bazında sabit kaydırmadan etkilenmediği için log-düzeltmeli skorla sonuç birebir aynı. Bu bir
tutarlılık kontrolü. Seçim burada val'deki 500 örneklik havuzdan yapıldı; gerçek hibrit `unlabeled_2000` havuzunu kullanır
ve havuz daha büyük olduğu için seçicilik daha yüksek olur. SST-2'de doymuş skorlarda eşitlikler var, sıralama kararsız olabilir.)

## 5. Uzunluk çeyrekleri (kelime)

| Set | Q1 | Q2 | Q3 | Q4 |
|---|---|---|---|---|
| SST-2 [2–12 / 12–19 / 19–26 / 26–49] | SF 0.862 · LLM 0.762 | 0.857 · 0.742 | 0.895 · 0.827 | 0.880 · 0.776 |
| CR [3–12 / 12–19 / 19–27 / 27–78] | 0.907 · **0.754** | 0.876 · 0.772 | 0.868 · 0.838 | 0.899 · 0.861 |
| TREC [3–7 / 7–9 / 9–12 / 12–24] | 0.787 · 0.720 | 0.758 · 0.684 | 0.790 · **0.602** | 0.737 · **0.600** |
| AG [13–31 / 31–37 / 37–43 / 43–171] | 0.815 · 0.593 | 0.856 · 0.539 | 0.870 · 0.550 | 0.845 · 0.601 |

SF tarafında uzunlukla sistematik bir eğilim yok (çeyrekler arası en fazla 5.5 puan). LLM tarafında iki ters yönlü eğilim var.
CR'de kısa yorumlar zor: Q1'de 0.754, Q4'te 0.861, fark +10.7. TREC'te uzun sorular zor: Q1'de 0.720, Q4'te 0.600, fark −12.0.
AG'de uzunluk etkisi yok; orada sorun önsel.

## 6. Maliyet profili (aynı CPU, i7-1165G7)

| Set | Etiket (8×K) | SF eğitim (s) | SF ms/örnek | LLM ms/örnek | LLM/SF | Duvar saati başabaşı* |
|---|---|---|---|---|---|---|
| SST-2 | 16 | 193.4±26.0 | 34.0±0.7 | 1362.8 | 40× | ≈146 örnek |
| CR | 16 | 219.9±29.3 | 36.8±1.3 | 1455.6 | 40× | ≈155 |
| TREC | 48 | 313.0±32.9 | 17.7±0.7 | 2104.6 | 119× | ≈150 |
| AG News | 32 | 709.8±87.5 | 83.1±2.8 | 1824.8 | 22× | ≈408 |
| Toplam | 112 | 1436±128 | — | 3084 s (2301 örnek) | — | — |

\*Başabaş = SF eğitim süresi / (LLM ms − SF ms). Bu, SF eğitim + çıkarım süresinin LLM çıkarım süresine eşitlendiği değerlendirme
örneği sayısı. Bu sayının üstünde SF duvar saatinde de ucuz kalıyor. Etiketleme maliyeti (insan) bu hesaba dahil değil; bu tablo
için ham sayı 16–48 etiket. LLM yükleme süresi 3.9 s. Parametre sayısı SF 109.5 M, LLM 1543.7 M.

## 7. Küçük sınıf uyarısı

TREC abbreviation'ın val'de **n=8** örneği var. Recall'da bir örnek 12.5 puana karşılık geliyor; SE(p=0.5) ≈ 0.177. SF ABBR recall'unun
seed std'si 0.168 tamamen bu nicemlemeden kaynaklanıyor. LLM ABBR recall'u (0.875) ile SF'ninki (0.800) arasındaki fark **yorumlanamaz**.
Bu sınıfla ilgili iddia makro-F1 üzerinden ve "n=8" notuyla verilmeli. Öte yandan SF'nin ABBR'yi fazla tahmin etmesi
(16.6 description örneği/seed) n=107'lik description sınıfında ölçüldüğü için yorumlanabilir.

## 8. Kırmızı bayrak / tutarlılık taraması

- Örnek sırası ve gold, 6 koşumun hepsinde birebir aynı (betikte assert ile doğrulandı). Val dosyasının sırası da preds ile aynı.
- SF'nin 5 seed'i farklı tahmin üretiyor (kararsız örnek oranı 0.21–0.39), yani R5 sağlanıyor.
- LLM hataları tek yönlü. Bu bir **arıza** değil, çıpada belgelenmiş yanlılık (Zhao 2021 majority-label bias). Yine de
  AG'deki 0.612 World oranı, prompt v1'deki "World = world news and politics" tanımının geniş kapsamlı olmasıyla da
  açıklanabilir; prompt duyarlılığı kolunda ayrıca bakılmalı.
- Kırmızı bayrak: **0**. Not: §2'deki log-düzeltme kazancı (+28.5) eşiğe yakın; ileride bir kart olursa İNCELE hazırlığı yapılmalı.

---

## Ölçülmüş zayıflıklar (hipotez hammaddesi; kart DEĞİL)

1. **LLM etiket-önsel yanlılığı (en büyük hata kütlesi, AG News).** LLM'in AG hatalarının %86'sı (184/214) "World"
   yönünde; Sports recall'u 0.336; tahmin dağılımının TV mesafesi 0.362. Etiketsiz log-uzayı önsel düzeltmesi val
   tanısında doğruluğu 0.572'den 0.857±0.006'ya çıkarıyor (2-kat CV, +28.5). SST-2'de bu kazanç +7.6, CR'de +2.3, TREC'te −2.4.
   → **Aile:** konu.md strateji 3 "prompt duyarlılığı" + çıpa 3b "kalibrasyon" alt kolu (contextual calibration / PMI_DC).
   Kütüphanede en yakın aile **A8** (çıkarım-zamanı kalibrasyon/eşik). Literatür ölçeği: Zhao 2021 AG +30.0 / +18.5;
   "görülmemiş kadar iyi" eşiği >30 puan. Ham log-olasılıklarla ve val dışı bir önselle (N/A girdisi veya unlabeled_2000) ölçülmeli.
2. **LLM aşırı güveni, naif yönlendirmeyi ve olasılık birleşimini bozuyor.** LLM ECE'si 0.167–0.316, SF'ninki 0.041–0.067.
   SF'nin en düşük güven çeyreğinde bile LLM daha kötü (AG −17.8, CR −7.7). Güvene dayalı naif yönlendiricinin kazancı en çok +0.5
   puan (TREC, %10), %30'da her sette ≤0. Eşit olasılık ortalaması −7.4 (SST-2) ve −12.3 (AG) puan. Buna karşılık oracle tavanı
   SF'nin +5.5 ile +11.0 puan üstünde.
   → **Aile:** konu.md strateji 5 (karar kuralı) / **A13 hibrit-router**. Router, LLM kalibre edilmeden (zayıflık 1)
   çalışmıyor. Router kartı varsa ebeveyni kalibre LLM olmalı; yanlış-seçim analizi zorunlu (A13 riski).
3. **Sınıf-dengeli LLM sahte etiketleri yüksek doğrulukta, ama TREC "entities" sınıfında değil.** Sınıf başına en emin
   16 örnek seçildiğinde doğruluk SST-2/CR 1.000, AG 0.953, TREC 0.792. TREC entities'te bu değer 0.25–0.47 aralığında. Güvene göre
   **dengesiz** seçim ise tek sınıfa yığılıyor (AG'de en emin %25'in %96'sı World). Bu yüzden sahte-etiket seçimi sınıf-dengeli olmalı.
   → **Aile:** konu.md strateji 4 "LLM pseudo-label → SetFit" (**A13/A10**). Çıpa beklentisi: öğretmene göre +8–14 puan
   (Gera 2022). Pseudo-label havuzu `unlabeled_2000` (test ile kesişimi 0; manifest). TREC'te entities için ayrı önlem veya kapsam notu gerekiyor.
4. **SetFit'in seed (örneklem) varyansı tahmin-önseli kaymasından geliyor.** SST-2 std 0.040'ın kaynağı seed0
   (0.806; tahminlerin 0.64'ü negative, positive recall'u 0.659). AG std 0.033 Business/Sci/Tech sınırında (sınıf recall std'si
   0.118/0.112). Kararsız örnek oranı 0.21–0.39. Few-shot uzunluğu ve TF-IDF temsil benzerliği varyansı tutarlı biçimde açıklamıyor
   (r işaretleri setten sete değişiyor; n=5). 5-seed oyu +2.7 ile +4.2 puan getiriyor.
   → **Aile:** **A10** (örnek seçimi: çeşitlilik/k-means; LLM ile dengeli seçim) varyansı düşürmeye aday. **A9** ensemble yalnız tablo
   kapatıcı (5× maliyet). LLM'in etiketsiz sınıf-önsel bilgisi SF başlığının eşik kaymasını düzeltmek için de kullanılabilir (A13 alt varyantı).
5. **TREC'te iki tarafın ortak anlamsal sınırı.** Hataların büyük bölümü entities↔description↔human sınırında: LLM entities recall'u
   0.405, SF description recall'u 0.609. İki tarafın aynı anda yanıldığı örnek oranı 0.124, setler arasında en yüksek değer.
   Önsel düzeltmesi burada işe yaramıyor (−0.1 / −2.4). TREC etiket kütlesi 0.906.
   → **Aile:** konu.md strateji 3 "prompt duyarlılığı" (verbalizer/etiket tanımı; çıpa §2.3'te Zhao/Min/Gao TREC sözcükleri farklı).
   Kütüphanede **A12** (protokol: tek prompt yerine dağılım raporu). Beklenen yayılım birkaç puandan onlarca puana kadar (Holtzman 2021).
6. **Maliyet ekseni (karar kuralı için ham sayı).** LLM örnek başına SF'den 22–119 kat yavaş. SF eğitimi (193–710 s) duvar saatinde
   146–408 değerlendirme örneğinde amorti oluyor. Bunun karşılığında SF 16–48 insan etiketi gerektiriyor.
   → konu.md strateji 2 (maliyet-performans eğrisi) ve strateji 5 (karar kuralı). Manipülasyon değil, analiz ekseni (**A12**).
