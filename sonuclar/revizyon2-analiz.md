# Revizyon 2 analizleri (hakem tur 2) — PLAN DIŞI, BETİMSEL

*Üretim: `varyantlar/K6_makale/revizyon2_analiz.py` · 2026-10-23 16:35 · 2.2 s CPU. Model çağrısı yok; seçim/ayar yok. Yeniden-üretim kontrolleri: 24, max |fark| = 1.1e-16.*

## A. A1 (aritmetik) vs H01 (log-ortalama): test tahmin dağılımı ve önsel

ham: argmax s; H01: argmax s − ort_{U400_k} s (log-ortalama; = softmax(s)/g, g = softmax(ort s) geometrik önsel); A1: argmax softmax(s)/p̄, p̄ = ort_{U400_k} softmax(s) (aritmetik önsel, ≈BC). Düzeltme genişliği = max_c log(önsel_c) − min_c log(önsel_c) [nat]: tahmini bir sınıftan ötekine çevirebilecek en büyük log-oran kayması. Doyum: max_c softmax ≥ 0.99.

| set | ham çoğunluk (sınıf) | H01 çoğunluk | A1 çoğunluk (sınıf, k0..k4) | TV ham / H01 / A1 | acc ham / H01 / A1 | genişlik aritm. / geom. [nat] | değişen A1↔H01 (pay) | A1 = ham pay | doyum test ≥0.99 |
|---|---|---|---|---|---|---|---|---|---|
| sst2 | 0.735 (negative) | 0.633 | 0.715 (negative,negative,negative,negative,negative) | 0.234 / 0.132 / 0.214 | 76.50 / 86.36 / 78.52 | 1.03 / 5.97 | 149 (0.082) | 0.980 | 0.844 |
| cr | 0.513 (negative) | 0.511 | 0.510 (negative,negative,negative,negative,negative) | 0.133 / 0.110 / 0.131 | 84.59 / 86.51 / 84.70 | 0.07 / 0.92 | 15 (0.020) | 0.997 | 0.799 |
| trec | 0.350 (DESC) | 0.274 | 0.317 (DESC,DESC,DESC,DESC,DESC) | 0.152 / 0.120 / 0.139 | 68.20 / 74.84 / 67.48 | 3.51 / 8.23 | 100 (0.200) | 0.954 | 0.260 |
| agnews | 0.619 (World) | 0.276 | 0.479 (World,World,World,World,World) | 0.369 / 0.049 / 0.229 | 57.21 / 84.47 / 69.65 | 1.84 / 8.83 | 1654 (0.218) | 0.856 | 0.344 |

Sınıf başı önsel (5 alt küme ort.) ve tahmin oranı:
- sst2 (negative, positive): p̄ aritm. 0.736, 0.264 · geom. 0.997, 0.003 · tahmin ham 0.735, 0.265 · H01 0.633, 0.367 · A1 0.715, 0.285 · altın 0.501, 0.499
- cr (negative, positive): p̄ aritm. 0.504, 0.496 · geom. 0.708, 0.292 · tahmin ham 0.513, 0.487 · H01 0.490, 0.510 · A1 0.510, 0.490 · altın 0.380, 0.620
- trec (DESC, ENTY, ABBR, HUM, NUM, LOC): p̄ aritm. 0.329, 0.197, 0.011, 0.196, 0.109, 0.158 · geom. 0.193, 0.274, 0.000, 0.525, 0.000, 0.008 · tahmin ham 0.350, 0.200, 0.018, 0.120, 0.084, 0.228 · H01 0.274, 0.137, 0.088, 0.107, 0.187, 0.207 · A1 0.317, 0.208, 0.030, 0.123, 0.094, 0.228 · altın 0.276, 0.188, 0.018, 0.130, 0.226, 0.162
- agnews (World, Sports, Business, Sci/Tech): p̄ aritm. 0.624, 0.100, 0.153, 0.123 · geom. 0.984, 0.000, 0.007, 0.008 · tahmin ham 0.619, 0.097, 0.153, 0.131 · H01 0.276, 0.271, 0.253, 0.201 · A1 0.479, 0.164, 0.187, 0.171 · altın 0.250, 0.250, 0.250, 0.250

## B. TREC D_k kalıpları

Kalıplar: `what_is` = `^what (is|are|was|were)\b`; `what_is_kisa` = `^what (is|are|was|were) (an? |the )?\S+( \S+)? \?$`; `stand_for` = `\bstands? for\b`; `mean` = `\bmean(s|ing)?\b`; `full_form_abbr` = `full form|abbreviat|acronym`

| seed | ABBR what_is | ABBR what_is_kisa | ABBR stand_for | ABBR mean | ABBR full_form | DESC what_is | DESC what_is_kisa | SF test DESC→ABBR | …bunların what_is olanı | DESC recall what_is / diğer (test) |
|---|---|---|---|---|---|---|---|---|---|---|
| s0 | 4 | 2 | 2 | 1 | 4 | 5 | 2 | 13 | 9 | 0.89 / 0.69 |
| s1 | 2 | 1 | 6 | 0 | 1 | 3 | 2 | 11 | 5 | 0.93 / 0.56 |
| s2 | 5 | 1 | 0 | 1 | 5 | 4 | 1 | 113 | 109 | 0.11 / 0.69 |
| s3 | 3 | 1 | 5 | 0 | 2 | 5 | 0 | 92 | 86 | 0.26 / 0.56 |
| s4 | 6 | 2 | 1 | 1 | 4 | 5 | 2 | 88 | 83 | 0.27 / 0.56 |
- val_desc: n=107, what_is 48 (0.45), what_is_kisa 11 (0.10), stand_for 1 (0.01), mean 7 (0.07), full_form_abbr 1 (0.01)
- test_desc: n=138, what_is 122 (0.88), what_is_kisa 114 (0.83), stand_for 0 (0.00), mean 6 (0.04), full_form_abbr 0 (0.00)
- val_abbr: n=8, what_is 2 (0.25), what_is_kisa 0 (0.00), stand_for 5 (0.62), mean 1 (0.12), full_form_abbr 2 (0.25)
- test_abbr: n=9, what_is 2 (0.22), what_is_kisa 1 (0.11), stand_for 5 (0.56), mean 2 (0.22), full_form_abbr 3 (0.33)

SF-8 doğrulama DESC→ABBR (what_is olanı) ve DESC recall what_is / diğer: s0: 11 (3), 0.79 / 0.51; s1: 12 (3), 0.54 / 0.58; s2: 20 (15), 0.56 / 0.64; s3: 20 (12), 0.65 / 0.66; s4: 20 (11), 0.58 / 0.59

D_k ABBR metinleri:
- s0: What do the letters ZIP stand for in the phrase `` ZIP code '' ? | What is AFS ? | What does INRI stand for when used on Jesus ' cross ? | What is the abbreviated expression for the National Bureau of Investigation ? | What 's the abbreviation for trinitrotoluene ? | What does the acronym CPR mean ? | What is the abbreviation of the International Olympic Committee ? | What is RCD ?
- s1: What does CNN stand for ? | What does pH stand for ? | What does RCA stand for ? | What is p.m. an abbreviation for , as in 5 p.m. ? | What does the `` c '' stand for in the equation E=mc2 ? | What does IQ stand for ? | What is SAP ? | What does the `` blue ribbon '' stand for ?
- s2: What is the abbreviation of General Motors ? | What is RAM in the computer ? | What is p.m. an abbreviation for , as in 5 p.m. ? | What does LOL mean ? | What is the correct way to abbreviate cc. at the bottom of a business letter ? | What 's the abbreviation for trinitrotoluene ? | What is DEET ? | CPR is the abbreviation for what ?
- s3: What is AFS ? | What does VCR stand for ? | What does e.g. stand for ? | What does HIV stand for ? | What does IQ stand for ? | What does INRI stand for when used on Jesus ' cross ? | What is the acronym for the rating system for air conditioner efficiency ? | What is the abbreviation of the company name ` General Motors ' ?
- s4: What is SAP ? | What is the abbreviation of the International Olympic Committee ? | What is the abbreviation of the company name ` General Motors ' ? | What is DTMF ? | What is the abbreviation of General Motors ? | What is the abbreviated form of the National Bureau of Investigation ? | What does NECROSIS mean ? | What does HIV stand for ?

D_k DESC metinleri:
- s0: What does hazmat stand for ? | Define the Pheonix Club ? | What is the Bernoulli Principle ? | What is `` the computer for the rest of us '' ? | What is Butterfield 8 in Butterfield 8 ? | What is a plant supplement ? | How do you box train a cat ? | What are the seven deadly sins ?
- s1: What does `` antidisestablishmentarianism '' mean ? | What kind of greeting is appropriate to send on Yom Kippur ? | Why are the ears your center of balance ? | What is Sinn Fein ? | What is a leper ? | How do you make a computer chip ? | What exactly , specifically does sleep do for you ? | What is an example of an actual case of using the Fourteenth Amendment ?
- s2: What is a bourdon tube ? | What is the meaning of the name Kathryn ? | How is Easter Sunday 's date determined ? | Why are there Braille things on the ATM machines that people drive through ? | How does James Bond like his martinis ? | Why was Henry Ford 's first automobile calleda Model T & his second type of automobile , introduced in 1928 , called a Model A ? | What was a Mae West on a World War II battleship ? | What is meant by blood SED rate ?
- s3: What is the difference between optical and digital video ? | What 's the meaning of the name Tatiana ? | What is the origin of the word `` sideburns '' ? | What is Archimedes famous for ? | What is the difference between jazz and blues ? | What are the seven deadly sins ? | How do you get dates with the `` Hooters '' girls ? | How does ultraviolet light damage the DNA of skin cells ?
- s4: What are the words to the song sung by `` Banana in Pajamas '' ? | What are manifest and latent function theories ? | What is an ecological niche ? | What is `` bloodhound '' ? | How did Rocky Marciano die ? | How did Jayne Mansfield die ? | What is gymnophobia ? | What 's the state motto of California ?

## C. tab_ablasyon etkin n

- ham_ort: özdeş=True → etkin n=1 (val_acc_ham_{})
- abl_icerikserbest: özdeş=True → etkin n=1 (abl_icerikserbest_val_acc_{})
- abl_u2000: özdeş=True → etkin n=1 (abl_u2000_val_acc_{})
