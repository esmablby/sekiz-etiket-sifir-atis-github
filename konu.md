# Konu Kartı — 1.9 · 8 Etiket mi, Sıfır mı? Küçük Sınıflandırma Görevlerinde SetFit vs Sıfır-Atış LLM

*Kaynak: konu-katalogu.json (yz5), oluşturulma: 2026-10-09*

| Alan | Değer |
|---|---|
| Kategori | 01 — Doğal Dil İşleme & LLM |
| Konu kodu / id | 1.9 / nlp-9 |
| İngilizce başlık | 8 Labels or Zero? SetFit versus Zero-Shot LLM Prompting on Small Classification Tasks |
| Zorluk | 2 · orkestra uyumu: Yüksek |
| Süre tahmini | 2 hafta |
| Yayın hedefi | Bildiri |

## Veri seti
- **Ad:** 4–6 küçük sınıflandırma seti
- **Detay:** SST-2, CR, TREC, AG News vb. · HF datasets
- **URL:** https://github.com/huggingface/setfit

## Rakip (otoriter yöntem / baseline)
- **Ad:** İki taraf: SetFit (8 örnek) ve sıfır-atış prompt
- **Kod / protokol:** setfit + küçük açık LLM veya API (sıcaklık=0, sabit prompt)
- **Literatürdeki sonuç (replikasyon çıpası):** İki yaklaşımın maliyet-performans dengesi literatürde sistematik ölçülmemiş

## Hedef ve metrik
- **Hedef:** “Ne zaman hangisi?” karar kuralı + hibrit yaklaşım
- **Ana metrik:** Accuracy + maliyet (etiketleme vs API vs gecikme)

## Katalogdaki iyileştirme stratejisi (manipülasyon adayları — ön-kayıt için ham liste)
1. Ajan iki baseline’ı da koşar: SetFit ve sıfır-atış LLM
2. Maliyet-performans eğrisi: etiketleme maliyeti vs API maliyeti vs çıkarım gecikmesi
3. Prompt duyarlılığı analizi
4. Hibrit: LLM pseudo-label → SetFit eğitimi
5. Katkı: pratik karar kuralı (uygulamacılar için değerli)

## Donanım / sistem
- **GPU:** SetFit tarafı 8GB · LLM tarafı API ile GPU’suz olabilir
- **Sistem:** Ubuntu 22.04 · setfit + transformers (deterministik metrik kullan; sıcaklık=0)

## Kullanıcı notları / kısıtlar (elle doldur)
- **Yetki (2026-10-18):** Kullanıcı tüm K1–K6 kararlarını şefe devretti ("şartlar neyse sen otomatik yap,
  projenin sonuna kadar"). Şef öneriyi uygular ve gerekçesini `orkestrasyon_durumu.md` kapı tablosuna yazar;
  yalnız ücretli/dışa açılan geri alınamaz adımlarda durur. İlk hipotez kartı onayı ve K5 çıkış seçimi bu
  yetkiye dayanarak şef tarafından verilir ve kayda geçer.
- Hesaplama hedefi (yerel / ssh / colab): **B — bu makine, CPU** (Intel i7-1165G7 4C/8T, Iris Xe kullanılmaz,
  32 GB RAM; `env/ortam-yerel.md` rc=20 → ortam kurulduktan sonra rc=10 beklenir).
- Sıfır-atış LLM: **yerel Qwen2.5-1.5B-Instruct** (CPU, greedy/sıcaklık=0, sabit prompt; etiket-olabilirlik
  puanlaması). 3B yalnız bütçe kalırsa ek nokta olarak. Ticari API kapsam dışı (ücret + sürüm kayması).
- Zaman bütçesi (saat) ve tur sayısı üst sınırı: **8 tur / 40 hesaplama saati.** 8-shot için **5 rastgele
  örneklem** (seed 0–4). Durma kuralı: ardışık 2 tur validation Δ<0.5 puan → K5.
  **Netleştirme (2026-10-18, K4 tur 1 öncesi, koşumdan önce):** Δ **kol bazında** izlenir — LLM kolu
  (ebeveyn zinciri baseline_llm0) ve SetFit/hibrit kolu (ebeveyn zinciri baseline_setfit); her kolun Δ'sı kendi
  zincirinin o ana kadarki en iyi TUT'lu varyantına göre. K5'e geçiş: **her iki kolda da** ardışık 2 tur Δ<0.5
  puan, ya da bütçe (8 tur / 40 CPU-sa, K4'ten sayılır) biter.
- Kapsam dışı bırakılanlar: >3B LLM'ler, ticari API'ler, GPU gerektiren ince ayar (LoRA vb.), çok dilli setler.
- **K5 kararı (2026-10-23, şef, devredilmiş yetki):** Çıkış **B — GEÇEMEDİ, ANLAŞILDI** (analiz makalesi). Tez: 8 etiketli SetFit'in ham sıfır-atış LLM'e testteki +11.5 puan üstünlüğü etiketsiz önsel kalibrasyonla kapanıyor (+0.1 [−1.2, +1.3]); kalan işaret prompt'a bağlı; val sıralamaları (TREC) teste taşınmıyor. Ayrıntı `sonuclar/karar.md`.
