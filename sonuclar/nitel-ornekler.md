# Nitel panel — test örnekleri (makale için sonradan eklendi)

*Üretim: `varyantlar/K6_makale/nitel_ornek_sec.py` · 2026-10-23 03:57 · 0.4 s CPU · seed 20261023 · deney-gelistirici (K6). Kaynak koşumlar: LLM v1 `20261019-123454_baseline_llm0-test_s0`; SF 5 seed (`baseline_setfit-test` s0–s4).*

## Ölçüt (betikte sabit, seçimden önce yazıldı)

```text
SEÇİM ÖLÇÜTÜ (koşumdan/sonuca bakmadan önce yazıldı; 2026-10-23, deney-gelistirici; şef onaylı öneriyle aynı)
1. Havuz: her setin TAM resmî test kümesi (SST-2 1821, CR 753, TREC 500, AG News 7600). Geçerli test koşumları k5_analiz
   tanımıyla (aşama 3, kuyruk k5-test-v2…v5, rc=0).
2. Kollar: LLM v1 ham = `baseline_llm0-test` `pred`; LLM v1 kalibre = aynı koşumun `pred_kal` (U0[:100] önseli);
   SF = `baseline_setfit-test` s0..s4. "SF doğru" = 5 seed'in en az 3'ünde doğru; "SF yanlış" = en çok 2'sinde doğru.
3. Kategoriler (örtüşebilir; her biri ayrı ayrı tanımlıdır):
   (i)   ham LLM yanlış ∧ kalibre LLM doğru
   (ii)  kalibre LLM doğru ∧ SF yanlış
   (iii) SF doğru ∧ kalibre LLM yanlış
   (iv)  SF yanlış ∧ ham LLM yanlış ∧ kalibre LLM yanlış
4. Seçim: her (set, kategori) için kategori üyeleri test_index'e göre sıralanır; numpy default_rng([20261023, set_no, kat_no])
   ile 1 örnek seçilir (set_no: sst2=0, cr=1, trec=2, agnews=3; kat_no: i=0 … iv=3). Kategori boşsa "—".
5. Her (set, kategori) için kategori boyutu (üye sayısı ve setteki payı) raporlanır.
6. Metin boşlukları tekleştirilip 200 karakterde kırpılır ("…"). Başka hiçbir süzme/değiştirme yapılmaz.
```

## Kategori boyutları (üye sayısı / setteki pay)

| set | n | (i) ham LLM yanlış → kalibre LLM doğru | (ii) kalibre LLM doğru ∧ SF yanlış | (iii) SF doğru ∧ kalibre LLM yanlış | (iv) hepsi yanlış (SF, ham, kalibre) |
|---|---|---|---|---|---|
| SST-2 | 1821 | 182 (10.0%) | 107 (5.9%) | 178 (9.8%) | 69 (3.8%) |
| CR | 753 | 5 (0.7%) | 37 (4.9%) | 83 (11.0%) | 28 (3.7%) |
| TREC-6 | 500 | 62 (12.4%) | 58 (11.6%) | 64 (12.8%) | 44 (8.8%) |
| AG News | 7600 | 2215 (29.1%) | 409 (5.4%) | 521 (6.9%) | 629 (8.3%) |

Kategoriler örtüşebilir (ör. (i) ile (ii)); satır toplamı n'ye eşit olmak zorunda değildir.

## Seçilen örnekler (set × kategori başına 1)

| set | kat. | test_index | metin (≤200 krk) | gold | LLM ham (p) | LLM kal (p) | SF (doğru seed / 5; çoğunluk) |
|---|---|---|---|---|---|---|---|
| SST-2 | (i) | 950 | this road movie gives you emotional whiplash , and you 'll be glad you went along for the ride . | positive | negative (0.99) | positive (0.66) | 5/5; positive |
| SST-2 | (ii) | 643 | it will come as no surprise that the movie is n't scary . | negative | negative (1.00) | negative (1.00) | 2/5; positive |
| SST-2 | (iii) | 103 | at heart the movie is a deftly wrought suspense yarn whose richer shadings work as coloring rather than substance . | positive | negative (1.00) | negative (1.00) | 3/5; positive |
| SST-2 | (iv) | 85 | writer-director burger imaginatively fans the embers of a dormant national grief and curiosity that has calcified into chronic cynicism and fear . | positive | negative (1.00) | negative (0.99) | 2/5; negative |
| CR | (i) | 108 | having usb 2 . 0 makes for very fast transfers . | positive | negative (0.52) | positive (0.54) | 5/5; positive |
| CR | (ii) | 722 | i wash ours out with lysol each time i empty it , and that helps , but when its hot out- well , just be prepared . | negative | negative (1.00) | negative (1.00) | 1/5; positive |
| CR | (iii) | 464 | when you learn how to change some settings , you can make the quality even better | positive | negative (0.57) | negative (0.52) | 5/5; positive |
| CR | (iv) | 420 | i didnt get ipod because i dont especially like itunes ( no music i want , but thats just me ) and the creative product was cheaper ; . and i needed to be able to use wma files . | positive | negative (1.00) | negative (1.00) | 1/5; negative |
| TREC-6 | (i) | 84 | When was Rosa Parks born ? | NUM | LOC (0.93) | NUM (0.76) | 5/5; NUM |
| TREC-6 | (ii) | 181 | What is neuropathy ? | DESC | DESC (0.90) | DESC (0.86) | 2/5; ABBR |
| TREC-6 | (iii) | 325 | What does the technical term ISDN mean ? | ABBR | DESC (1.00) | DESC (0.65) | 5/5; ABBR |
| TREC-6 | (iv) | 3 | What is an atom ? | DESC | ENTY (0.95) | ENTY (0.95) | 2/5; ABBR |
| AG News | (i) | 2708 | Hackers Target Flaw in Microsoft's JPEG NEW YORK (AP) -- In a harbinger of security threats to come, hackers have exploited a newly announced flaw in Microsoft Corp. (MSFT) programs and begun circula… | Sci/Tech | World (0.52) | Sci/Tech (0.98) | 5/5; Sci/Tech |
| AG News | (ii) | 5935 | Swedes beam poetry into outer space (Reuters) Reuters - Swedish poets have broadcast their work into outer space by radio to give alien life forms -- if they exist -- a taste\of earthling literature. | World | World (0.99) | World (0.59) | 2/5; Sci/Tech |
| AG News | (iii) | 2580 | Hurricane Ivan blows Courts #39; profits away MILLIONS of pounds are likely to be wiped off profits at the Caribbean arm of furniture retailer Courts following the devastating impact of Hurricane Iva… | Business | World (1.00) | World (0.79) | 3/5; Business |
| AG News | (iv) | 336 | Chavez victory confirmed Caracas, Venezuela - The results of an audit support the official vote count showing that President Hugo Chavez won this month #39;s recall referendum in Venezuela, the head… | Business | World (1.00) | World (1.00) | 0/5; World |

p = kolun etiket kümesinde yeniden normalize edilmiş en yüksek olasılığı (`skorlar` / `skorlar_kal`). Seçim tohumludur; makalede bu tablodan örnek çıkarılırsa çıkarma gerekçesi yazılmalı, yerine elle örnek konmamalıdır. Not: manifestte elle işaretlenmiş AG test_index 0 adayı bu ölçütte ayrıcalıklı değildir (yalnız rastgele seçilirse görünür).

Lisans notu: AG News ticari olmayan kullanım içindir; alıntılar kısa tutulmuştur (≤200 karakter).
