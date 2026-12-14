# Baseline Replikasyonu — K3 (kuyruk `k3-baseline-v2`, aşama 3)

*2026-10-18 06:17 · CPU i7-1165G7 · yalnız aşama-3 koşumları (duman/ön-uçuş hariç)*
Ayrıntılı kapı çıktıları: `replikasyon-cr.md`, `replikasyon-agnews.md`.

## Rakip A — SetFit (paraphrase-mpnet-base-v2, 8 örnek/sınıf, 5 örneklem seed 0–4)

| Set | Bizim (val, ort ± std, n=5) | Literatür (test) | Kabul aralığı | Karar |
|---|---|---|---|---|
| CR | **0.887 ± 0.009** | 0.885 ± 0.019 (Tunstall T2) · 0.896 ± 0.015 (Pauli 2023) | [0.868, 0.913] | **YEŞİL** |
| AG News | **0.847 ± 0.033** | 0.829 ± 0.028 (Tunstall T2) · 0.828 ± 0.024 (Pauli 2023) | [0.803, 0.854] | **YEŞİL** |
| SST-2 | 0.874 ± 0.040 | 8-shot çıpası yok (makalede dev seti) | sağlık: [0.572, 0.950] | geçti |
| TREC (6 kaba) | 0.766 ± 0.015 | çıpa yok (makale 50 ince sınıf) | sağlık: [0.282, 0.974] | geçti |
| **Ortalama** | **0.844 ± 0.017** | — | — | — |

Seed bağlılığı (R5): 5 seed'in tahmin dizileri dört sette de birbirinden farklı (ör. CR s0↔s2: 30 örnekte farklı
tahmin). CR'de doğruluk değerlerinin yalnız iki farklı değer alması (269/301 ve 264/301) doğru sayısının tesadüfen
çakışmasıdır, seed bağlanmaması değildir.

Protokol farkları (etki yönü): ölçüm val (train havuzundan, 301–500 örnek) üzerinde, literatür test raporlar;
5 örneklem (makale 10); örneklem dosyaları setfit `create_samples` değil kendi tabakalı örnekleyicimiz;
gövde lr 2e-5 (resmî kodun fiilî değeri). Ayrıntı: `rakip/KURULUM.md`.

## Rakip B — Sıfır-atış Qwen2.5-1.5B-Instruct (prompt v1, etiket-olabilirlik, fp32, deterministik)

| Set | val_acc | çoğunluk tahmin oranı | ms/örnek |
|---|---|---|---|
| SST-2 | 0.778 | — | 1363 |
| CR | 0.807 | 0.538 | — |
| TREC | 0.638 | 0.336 | — |
| AG News | 0.572 | **0.612** (tek sınıfa eğilim) | 1825 |
| **Ortalama** | **0.699** | | toplam çıkarım 3084 s |

Hakemli çıpa yok (literatur-cipa.md §2) → sağlık kontrolü: tüm setlerde çoğunluk oranı + 0.05 üstü, tek-etiket
yığılması < 0.9, tavan altı, determinizm = 1 → **geçti**. LLM tek koşumdur (eğitim yok, seed sonucu değiştirmez);
leaderboard'daki "YETERSİZ SEED" işareti bu kol için bilinçli istisnadır — varyans kaynağı K4'te prompt
varyasyonuyla ölçülecek.

## Maliyet (aynı CPU)
SetFit: eğitim 1436 ± 128 s (4 set toplamı), çıkarım 34–83 ms/örnek. LLM: eğitim 0, çıkarım 1363–1825 ms/örnek
(SetFit'ten ~22–40× yavaş).

**K3 kararı: YEŞİL → K3.5.**
