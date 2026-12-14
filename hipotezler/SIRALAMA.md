# Hipotez Sıralaması — Konu 1.9 (K4a)

*Güncelleme: 2026-10-18, **tur 2**. Girdi: `sonuclar/tahlil-tur1.md` (+ `tahlil-tur1-veri.json`), `sonuclar/hata-analizi.md`,
`sonuclar/leaderboard.md`, H01–H03 Sonuç ve şef kararları, `gunluk/deney-gunlugu.md`, `notlar/literatur-cipa.md`.
Bütçe: 8 tur / 40 CPU-sa (K4'ten sayılır). Harcanan 12.48 sa (tur 1), kalan **≈ 27.5 CPU-sa / 7 tur**. Durma kuralı kol bazında:
SF/hibrit kolu **1/2**, LLM kolu **0/2** (gunluk, şef kararı).*

## Tur 1 — sonuç özeti (kayıt; kart üstleri değişmedi)

| Kart | Ebeveyn | Ölçülen (val, n=5) | Δ (tanımı) | Kart hükmü | Şef kararı | Gerçek maliyet |
|---|---|---|---|---|---|---|
| ALT-1 (altyapı) | `baseline_llm0` | önbellek val_acc_ort 0.6988 (ebeveynle uyum 1.000) | — | GEÇTİ | — | 5.62 sa (kuyruk) |
| H01 kalibre LLM | `baseline_llm0` 0.6988 | 0.7920 ± 0.0032 | ort Δ +9.32 (5/5 > 0; AG +28.3, SST-2 +8.2, CR +1.7, TREC −0.9) | kill yok; AG [+25,+30] bandı → 5 denetim, **(e) negatif kontrol başarısız (+21.4 ≥ +20)** | **İNCELE-teşhisli, TUT DEĞİL**; sonraki kartlarda kalibre LLM ön-kayıtta beyanla kullanılabilir | ≈ 0 (+ALT-1) |
| H02 hibrit (8 gold + 8 sahte/sınıf) | `baseline_setfit` 0.8436 | 0.8468 ± 0.0067 | seed-eşli ort Δ +0.33 (p=0.614; 3/2) | kill (ii) ort Δ ≤ +0.5 **tetiklendi** | **ÖLDÜR** | ≈ 4.75 sa |
| H03 sıfır-etiket SF | `baseline_setfit` (birincil eksen: öğretmen 0.6988) | 0.8098 ± 0.0121 | öğretmene +11.09 (5/5); SF'ye −3.38 (p=0.039) | kill yok; AG öğretmene +29.7 > +28 → İNCELE, teşhis temiz | **TUT (yalnız öğretmen ekseni)**; ana leaderboard'u ilerletmez | ≈ 2.11 sa |

Tahmin isabeti (kalibrasyon notu, sonraki P(başarı) kestirimleri için): H01 tahmini +4…+12 → +9.3 (içinde). H02 tahmini +0.5…+2.5 → +0.33 (altında;
P=0.50 verilmişti). H03 tahmini öğretmene +6…+13 → +11.1 (içinde). SF tarafındaki "küçük kazanç" tahminlerimiz iyimser çıktı.
Bu yüzden tur 2'de SF kolu kartlarının P(başarı)'sı daha temkinli verildi.

## Öldürülen / kapanan kartlar
- **H02 öldü** çünkü 8 gold'a eklenen sınıf-dengeli 8 LLM0 sahte etiketi/sınıf, SetFit'i seed gürültüsünün ötesinde iyileştirmedi
  (ort Δ +0.33 ≤ +0.5; kazanç yalnız AG'de +2.8, TREC/CR'de hafif kayıp; TREC entities sahte etiket saflığı 0.60). A13 ailesinin
  "LLM eğitim verisi üretir" ayarı kapandı. **H04 aynı aileyi şu farkla dener:** LLM eğitim verisine girmez, yalnız çıkarım
  zamanında SF'nin en emin olmadığı örneklerde karar verir. Böylece TREC'teki sahte etiket gürültüsü öğrenciye taşınmaz.
- **H01 kapandı (İNCELE-teşhisli, TUT değil).** Mekanizma iddiası "etiket-jetonu önsel düzeltmesi"ne daraltıldı. Kalibre LLM, H04'te
  ve (koşullu) H05'te **beyanla** bir bileşen olarak kullanılır. H01b (doğru kurulmuş negatif kontrol) açılmadı: sonuç zaten görüldü,
  kart keşifsel kalırdı (tahlil §2-B).
- **H03 kapandı (TUT, öğretmen ekseni).** "8 etiket mi, sıfır mı?" sorusunun sıfır-etiket veri noktası. SF kolunun ebeveyni olmaz.
- **A9 (5-seed oy) aday listesinden çıkarıldı.** 5 ayrık örneklemin oyu sınıf başına 40 gold etiket kullanıyor ve "8 etiket" önermesini
  bozuyor (tahlil §8.4). İstenirse "40-etiket referans çizgisi" olarak ≈ 0 CPU'yla raporlanabilir; karar kuralına ve leaderboard'a girmez.

## Tur 2 kartları

| Sıra | Kart | Kol / ebeveyn | Değişen tek şey | Hedeflenen ölçülmüş hata | Beklenen Δ (kaynak) | Görülmemiş eşiği | P(başarı)* | Maliyet (CPU-sa) | Skor = E[Δ]·P / maliyet | Onay |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | **H04** güven-kaskadı router | SF kolu / `baseline_setfit` (LLM bileşeni = H01_k, beyanlı) | SF_k güveninin en düşük ⌊0.10·N⌋ val örneğinin tahmini kalibre LLM'in tahminiyle değişir; eşik etiketsiz (q=0.10 sabit, transdüktif kantil) | Tamamlayıcılık boşluğu: oracle 0.917 vs SF 0.844 (+7.4); ham router ≤ +0.5 (hata-analizi zayıflık 2), nedeni etiket önseliydi | ort Δ **+0.2…+1.4** (merkez +0.6), seed-eşli, 4-set ort. (Varshney & Baral 2022 kaskad ≤ +2.18, dev-ayarlı; hata-analizi §4) | ort Δ > +3.0; set (seed-ort.) Δ > +5.0; seed-başı set Δ > +8.0 → İNCELE; router > oracle → KIRMIZI | 0.40 | ≈ 0.1 | 0.6 × 0.40 / 0.1 ≈ **2.4 puan/sa** | gerekmez; **şef kararı:** etiketsiz q birincil, çapraz uydurma yalnız referans (A4) |
| 2 | **H05** prompt/verbalizer duyarlılığı (RAPOR) | LLM kolu / `baseline_llm0` (seçim yok) | prompt metni: v1'e ek 4 şablon (v2 verbalizer, v3 asgari, v4 parafraz + metin-önce, v5 soru-cevap) | Zayıflık 5: TREC etiket kütlesi 0.906, "entity" karışıklığı; AG "World" tanımı; karar kuralının tek prompt'a bağlılığı (hakem riski) | Δ yok (rapor). Ön-kayıt: ham `val_acc_ort` max−min **3–15 puan**; kalibre std < ham std; ortalamada SF > LLM-kal 5/5 şablonda, SST-2/AG'de işaret dönmesi (Holtzman 2021, Zhao 2021, Mizrahi 2024) | herhangi bir şablon `val_acc_ort` > 0.894 ya da set max−min > 50 ya da tüm setlerde < 1 → İNCELE | — (rapor; sonuç sınıfı SAĞLAM / SET-DUYARLI / DUYARLI) | ≈ 4.7 (kuyrukla ≈ 5.2); v5 düşerse ≈ 3.6 | leaderboard skoru tanımsız. Bilgi değeri: karar kuralının sağlamlık kanıtı | gerekmez (protokol raporu, protokol değişikliği değil) |

*P(başarı) = öldürme kuralını geçme olasılığına dair öznel kestirim. H04 için: beklenen aralığın merkezi (+0.6) öldürme eşiğinin (+0.5)
hemen üstünde. Tur 1'de SF kolu tahminleri iyimser çıktı (H02). CR'de kayıp riski var. Bu yüzden P 0.5'in altında tutuldu.*

**Tur 2 toplam tahmini: ≈ 4.8 CPU-sa** (H04 0.1 + H05 4.7; kuyruk ek yüküyle ≈ 5.3). v5 düşürülürse ≈ 3.7. Tur 2'den sonra
kalan ≈ 22–23 CPU-sa / 6 tur. Kuyruk `--paralel 1` ile koşmalı (H05 LLM süre ölçümü maliyet eksenine giriyor).

## Neden bu sıra
1. **H04 önce.** Tur 2'de ana leaderboard'u (SF kolu) ilerletebilecek tek aday bu. Konu kartının çekirdek hedefini ("ne zaman hangisi + hibrit")
   doğrudan sınıyor. Maliyeti ≈ 0, çünkü mevcut preds üzerinde son-işlem olarak çalışıyor. Skoru en yüksek kart. Sonucu tur 3 planını
   değiştirir: H04 TUT alırsa H05'in koşullu router-duyarlılık kırılımı devreye girer ve kalibre-öğretmen kartı yeniden değerlendirilir.
   Tasarımdaki dört kilit karar kartta açıkça ön-kayda alındı:
   (a) LLM bileşeni H01_k'dir ve İNCELE statüsü beyan edilir; ham LLM0 ablasyon A1'de;
   (b) seed eşleşmesi SF_k ↔ U_k, duyarlılık A5'te;
   (c) eşik etiketsizdir: q=0.10 sabit, SF güveninin transdüktif kantili. q'nun K3.5 ham-router tanısından etkilendiği beyan edildi;
   (d) çapraz uydurma (2-kat × 20 tekrar) yalnız etiketli-dev referansıdır (A4). Gerekçe: set başına ≈150–250 etiket gerektiriyor,
   bu da A9'u reddettiren "8 etiket" ilkesini aynı biçimde bozar.
2. **H05 ikinci.** Leaderboard'a katkısı tasarım gereği sıfır. Ama LLM kolunun en büyük açık riski (tek prompt) ve makalenin karar kuralının
   sağlamlığı buna bağlı. Konu kartının strateji 3'ü ("prompt duyarlılığı") de bunu doğrudan istiyor. Öldürme kuralı yerine ön-kayıtlı
   E1–E5 beklentileri, G1–G3 geçersizlik kuralları ve betikle belirlenen bir sonuç sınıfı var. Böylece sonuç sonradan rasyonalize edilemez.
   Maliyeti tur 2'nin neredeyse tamamı. Şablon sayısı (4 ek) talimattaki "3–5 şablon" aralığının üst ucunda tutuldu (v1 dahil n=5).
   Bütçe sıkışırsa v5 düşer (n=4).
3. Kartlar birbirinden bağımsız ve her sırayla koşabilir. H04'ün CPU'su ihmal edilebilir olduğundan önce koşması tur 3 kararını erkene çeker.

## Ertelenen / reddedilen tur 2 adayları (kart DEĞİL)
- **Kalibre öğretmenli sahte etiket (H03'ün öğretmen = H01 sürümü) → ERTELENDİ (tur 3, koşullu).** Gerekçe: (i) H03'te sınıf-dengeli seçim
  öğretmen önselini zaten nötrlüyor. AG'de H03 − H01 yalnız +1.4 (tahlil §4). Kalibrasyon yalnız sınıf-içi marj sıralamasını ve argmax kümesini
  biraz değiştirir. (ii) Hedeflenebilecek kütle (TREC entities/abbr saflığı 0.60/0.625, AG Business 0.85) anlamsal karışıklıktan geliyor,
  önselden değil (tahlil §5). Beklenen kazanç öğretmen ekseninde +0…+1 puan. (iii) İki kolun hiçbirini ilerletmiyor: SF'ye göre Δ negatif
  bekleniyor, LLM kolunun ebeveyni değil. (iv) Maliyeti ≈ 2.2–2.8 sa, kalan bütçenin ≈ %10'u. Skor ≈ 0.5 × 0.3 / 2.5 ≈ 0.06 puan/sa.
  Yeniden açılma koşulu: H04 TUT alırsa ve tur 3'te bütçe kalırsa. Uyarı: U gold'uyla saflığı önceden tarayıp karar vermek "sıfır etiket"
  iddiasını kirletir; açılırsa yalnız etiketsiz ölçütle.
- **Maks-güven routerı (her örnekte daha emin model) → REDDEDİLDİ.** LLM log-olasılıkları kalibrasyondan sonra da doymuş durumda (SST-2'de log-marj
  ≈ 11 nat); kural pratikte "her şeyi LLM'e ver"e dönüşür ve TREC/CR'de büyük kayıp verir. Parametresiz yüzdelik sürümü H04-A3 olarak ölçülüyor.
- **Olasılık ortalaması / ürün (PoE) → REDDEDİLDİ.** Ham sürümü SST-2'de −7.4, AG'de −12.3 puan kaybettiriyor (hata-analizi §4). Log-ofset doymayı
  gidermiyor. Etiketsiz bir sıcaklık seçimi de yok; sıcaklığı etiketle seçmek 8-etiket önermesini bozar.
- **LLM-kestirimli sınıf önseliyle SF başlığının kaydırılması (zayıflık 4'ün A13 alt varyantı) → REDDEDİLDİ.** Kalibre LLM'in tahmin dağılımının TV
  mesafesi (0.05–0.19), SF'nin kendi TV'sinden (0.05–0.10) kötü. Önsel bilgisi SF'den daha bozuk bir kaynaktan gelir.
- **Qwen2.5-3B-Instruct sıfır-atış veri noktası (A4, LLM kolu) → tur 3 adayı, ŞEF KAPISI.** konu.md'ye göre 3B "yalnız bütçe kalırsa ek nokta".
  Bütçe kalıyor (≈ 22 sa). Karar kuralının ölçek eksenine (strateji 2) değer katar. Kart yazılmadı, çünkü 1.5B→3B sıfır-atış sınıflandırma
  farkı için doğrulanmış bir çıpa bu turda bulunamadı (Qwen2.5 teknik raporunun küçük-model tablosu okunmalı; arXiv:2412.15115). Ayrıca
  model revizyonunun sabitlenmesi (≈ 6 GB indirme) gerekiyor. Tahmini maliyet: val ≈ 1.7 sa + U100 ≈ 0.4 sa + kademeler ≈ 0.4 → ≈ 2.5 sa.
  Not: "daha büyük model kazandı" makale katkısı değildir (kütüphane A4). Değeri yalnız karar kuralı ve maliyet eğrisi içindir.
- **A10 etiketlenecek 8 örneğin etiketsiz seçimi (k-means çeşitliliği, U gömmeleri) → tur 3 adayı (düşük).** SF seed varyansını (zayıflık 4)
  hedefler ve 8-etiket bütçesini korur. Ancak konunun ana sorusunun kenarında (konu 1.7/1.8'in tezi), 5 seed × ≈ 26 dk ≈ 2.2 sa.
- **H05 genişletmesi (daha çok şablon, 3B ile duyarlılık):** H05 sonucu DUYARLI çıkarsa tur 3'te değerlendirilir.

## Tek-değişken ve bağımsızlık notları
- H04'ün ebeveyne göre diff'i yalnız "devredilen %10'un etiket kaynağı"dır. SF_k tahminleri değiştirilmeden kullanılır, bu yüzden Δ_k tamamen
  devredilen örneklerden gelir. Kalibrasyon (A8) LLM bileşeninin içinde bir girdi olarak durur. M2 açısından bu durum şef kararıyla (tur 1, seçenek A)
  beyanla kabul edildi. Kalibrasyonun payı A1 ablasyonunda ayrıştırılır.
- H05 ile H04 bağımsızdır. H05'in router kırılımı yalnız H04 TUT alırsa, ön-kayıtlı ve 0 CPU'luk bir rapordur; seçim yapılmaz.
- Hiçbir tur 2 kartı yeni etiket kullanmaz. Tek istisna H04-A4'tür ve ayrı anahtardadır, leaderboard dışında kalır.

## Durma kuralı projeksiyonu (kol bazında; karar şefin)
- **SF kolu (şu an 1/2):** H04 ort Δ ≥ +0.5 ve TUT → sayaç sıfırlanır. Aksi hâlde tur 2 sonunda **2/2**.
- **LLM kolu (şu an 0/2):** Tur 2'de LLM kolunda TUT adayı yok (H05 rapor kartı) → dürüst okuma **1/2**.
- K5 için iki kolun da 2/2 olması gerekir → en erken **tur 3 sonu**. Tur 3'te LLM kolunda ancak yeni bir kart (ör. 3B veri noktası) Δ ≥ 0.5
  verirse süre uzar.

## Şefe açık sorular (koşumdan önce karar gerekir)
1. **H04 eşik politikası:** birincil kural etiketsiz q=0.10 (önerim). Çapraz uydurma yalnız A4 referansı olarak kalır. Şef çapraz uydurmayı
   birincil isterse bu, "8 etiket + ≈N/2 dev etiketi" demektir ve koşumdan **önce** H04b açılmalıdır.
2. **H04 q=0.10'un val-etkilenmiş olması:** kartta beyan edildi (K3.5 ham-router tanısı). Kabul mü, yoksa q için val'e hiç dokunmamış bir kural mı
   isteniyor (ör. yalnız A3 parametresiz kuralı birincil yapmak)? Önerim kabul. A3'ün LLM'i %100 çağırması maliyet ekseninde dezavantajlı.
3. **H05 kapsamı:** 4 ek şablon (≈ 4.7 sa) mı, yoksa v5'siz 3 ek şablon (≈ 3.6 sa) mı?
4. **Durma sayacı:** H05 Δ üretmez. LLM kolunun tur 2 için 1/2 sayılmasını öneriyorum.
5. **Tur 3 için 3B veri noktası:** konu.md'nin "bütçe kalırsa" koşulu sağlanıyor. Şef açılmasını isterse çıpa (Qwen2.5 raporu, küçük-model tablosu)
   ve model revizyonu sabitlenerek kart yazılır.
