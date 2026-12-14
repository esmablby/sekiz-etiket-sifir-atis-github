# H05 — foreground duman (kuyruk `tur2-fg`, aşama 1) ve G2 ön-teşhisi

*2026-10-18 20:08–20:16, deney-yurutucu. Kuyruk `tur2` yazılmadan ÖNCE. Leaderboard'a girmez (aşama 1).*

Şablon sha256 (dondurulmuş; `kuyruk/tur2.beklenti.json` ile aynı):
v1 `f957129e65052d1381c403ae149353f6fc420b64ff3b587c6f1c66d7a25433e5` (scripts/prompts/prompt_v1.json, değişmedi) ·
v2 `73a16980f4bf0f9e8d0ab322a862271c731d5378982ce9d75fcf26f329820097` · v3 `d90732ff38251815e295917892817c5fba6455aff9bc1e7c0f1bfb1ea4cc1631` ·
v4 `36936b951a311bd4ff87a20801fd96858b97072b3f31165a0087054f1f1f44e2` · v5 `62c22fa9fa8d6471a725b97cf3bfe603c816bbb7fd6b64ad341a9e54101ccef6`

| run | şablon / set | n val / U | ham / kal | etiket kütlesi | ms/örnek (val) | not |
|---|---|---|---|---|---|---|
| `20261018-200830_H05_prompt_v1_tekrar_s0` | v1 / sst2 | 8 / U0[:4] | 0.750 / 1.000 | 1.000 | 1477 | **G1**: önbellekle argmax uyumu 1.000, maks \|Δlogp\| 3.1e-5 (< 1e-4); G3 determinizm 0.0 |
| `20261018-200940_H05_prompt_v2_s0` | v2 / agnews | 8 / U0[:4] | 0.500 / 0.750 | 0.997 | **5315** | "Sci/Tech" 3 jeton → ALT-1 çok-jetonlu yedek yolu (örnek başına ayrı ileri geçiş) |
| `20261018-201230_H05_prompt_v3_s0` | v3 / trec | 8 / U0[:4] | 0.625 / 0.625 | **0.145** | 1056 | **G2 tetiklendi** (kütle < 0.50) → teşhis aşağıda |
| `20261018-201437_H05_prompt_v4_s0` | v4 / cr | 8 / U0[:4] | 0.625 / 0.625 | 1.000 | 1795 | |
| `20261018-201542_H05_prompt_v5_s0` | v5 / sst2 | 8 / U0[:4] | 1.000 / 1.000 | 1.000 | 1339 | |

Hepsi rc=0, `test_` anahtarı yok, `prompt_sha_dogrulandi=1`. Küçük n'de doğruluklar anlamsızdır (yalnız çalışma denetimi).

## Çok-jetonlu verbalizer (v2) — maliyet bulgusu
v2 etiketleri jetonlaştırıldığında: SST-2/CR "terrible" 2 jeton, TREC "Abbreviation" 3, AG "Sci/Tech" 3 (diğer şablonlarda
bütün etiketler tek jeton, ilk jetonlar her sette ayrık). ALT-1 puanlama çekirdeği bu durumda toplam log-olasılığı (çıpa §2.3)
her örnek için ayrı, toplu olmayan bir ileri geçişle hesaplar; çekirdek kopyalanmadan kullanıldığından bu yol değiştirilmedi.
Sonuç: v2 örnek başına ≈ 2.8× daha pahalı (AG 5315 ms vs v1 1926). Kart bütçesi (4 şablon ≈ 4.2 sa) bunu içermiyordu.

## G2 ön-teşhisi — v3 düşük etiket kütlesi (kart: "teşhis edilir; kütle gerçekten düşükse şablon raporda kalır")
- Biçim/jetonlaştırma arızası DEĞİL: v3 sohbet şablonu doğru işleniyor (sistem mesajı verilmediği için Qwen varsayılanı
  "You are Qwen, created by Alibaba Cloud. You are a helpful assistant." devrede; kart beyanı), etiket sözcükleri v1 ile aynı ve tek jeton.
- İlk-jeton dağılımı (3 TREC + 3 SST-2 val örneği, tanı betiği, tam sözlük): v3'te en olası ilk jeton "The" (TREC 0.74–0.80,
  SST-2 0.38–0.56), ardından "Type"/"Label"/"This"; etiket jetonları ikinci planda. Kapanış talimatı ("Answer with exactly one
  label…") ve sınıflandırıcı sistem mesajı olmayınca model cümleyle yanıt vermeye başlıyor. Karşılaştırma: v5 aynı TREC
  örneklerinde etiket jetonuna 0.68–0.98 kütle veriyor.
- Hüküm: kütle gerçekten düşük (şablon özelliği). v3 **raporda kalır**, dağılıma girer; not düşülür. Kuyrukta v3 satırları
  `--g2-teshis` ile işaretlidir (`g2_acik=0`); diğer şablonlarda G2 kapısı (`g2_acik ∈ [0,0]`) aynen geçerlidir.
