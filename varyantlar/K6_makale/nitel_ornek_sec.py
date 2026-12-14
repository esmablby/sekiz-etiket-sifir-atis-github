# -*- coding: utf-8 -*-
"""nitel_ornek_sec.py — Nitel panel için test örneği seçimi, ÖNCEDEN YAZILMIŞ ölçütle (makale için sonradan eklendi —
deney-gelistirici, K6). Kiraz toplama yok: ölçüt aşağıda sabittir, seçim tohumlu rastgeledir, seçimden sonra elle değişiklik
yapılmaz. Model çağrısı yok, yeni koşum yok.

Çıktı: sonuclar/nitel-ornekler.md, sonuclar/nitel-ornekler.json
Kullanım: $PY varyantlar/K6_makale/nitel_ornek_sec.py
"""
import json
import time

import numpy as np

import k6_ortak as ko

OLCUT = """\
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
"""
SEED = 20261023
KATS = [("i", "ham LLM yanlış → kalibre LLM doğru"), ("ii", "kalibre LLM doğru ∧ SF yanlış"),
        ("iii", "SF doğru ∧ kalibre LLM yanlış"), ("iv", "hepsi yanlış (SF, ham, kalibre)")]


def main():
    t0 = time.time()
    G, _ = ko.gecerli()
    dL = G[("baseline_llm0-test", 0)]
    dSF = [G[("baseline_setfit-test", k)] for k in range(5)]
    sonuc = {"_uretim": {"betik": "varyantlar/K6_makale/nitel_ornek_sec.py", "tarih": time.strftime("%Y-%m-%d %H:%M"),
                         "seed": SEED, "not": "makale için sonradan eklendi; ölçüt önceden yazılı", "olcut": OLCUT,
                         "kosumlar": {"llm_v1": dL.name, "sf": [d.name for d in dSF]}},
             "kategori_boyutlari": {}, "ornekler": []}
    for si, st in enumerate(ko.SETLER):
        ad = ko.sinif_adlari(st)
        L = ko.preds(dL, st)
        S = [ko.preds(d, st) for d in dSF]
        n = len(L)
        for R in S:
            assert [r["test_index"] for r in R] == [r["test_index"] for r in L]
            assert all(a["gold"] == b["gold"] and a["text"] == b["text"] for a, b in zip(R, L))
        g = np.array([r["gold"] for r in L])
        ham = np.array([r["pred"] for r in L]) == g
        kal = np.array([r["pred_kal"] for r in L]) == g
        sfk = np.sum([np.array([r["pred"] for r in R]) == g for R in S], axis=0)
        sf = sfk >= 3
        maske = {"i": ~ham & kal, "ii": kal & ~sf, "iii": sf & ~kal, "iv": ~sf & ~ham & ~kal}
        sonuc["kategori_boyutlari"][st] = {k: {"n": int(maske[k].sum()), "pay": float(maske[k].mean())} for k, _ in KATS}
        sonuc["kategori_boyutlari"][st]["n_set"] = n
        for ki, (k, kad) in enumerate(KATS):
            uye = np.flatnonzero(maske[k])
            if len(uye) == 0:
                sonuc["ornekler"].append({"set": st, "kategori": k, "kategori_ad": kad, "kategori_n": 0, "ornek": None})
                continue
            j = int(np.random.default_rng([SEED, si, ki]).choice(uye))
            r = L[j]
            sf_tah = [int(R[j]["pred"]) for R in S]
            mod = max(set(sf_tah), key=sf_tah.count)
            sonuc["ornekler"].append({
                "set": st, "kategori": k, "kategori_ad": kad, "kategori_n": int(len(uye)),
                "ornek": {"test_index": int(r["test_index"]), "metin": ko.kirp(r["text"]), "metin_kirpildi": len(" ".join(r["text"].split())) > 200,
                          "gold": ad[r["gold"]],
                          "llm_ham": ad[r["pred"]], "llm_ham_olasilik": round(float(max(r["skorlar"])), 3),
                          "llm_kal": ad[r["pred_kal"]], "llm_kal_olasilik": round(float(max(r["skorlar_kal"])), 3),
                          "sf_dogru_seed": int(sfk[j]), "sf_tahminler_s0_s4": [ad[x] for x in sf_tah], "sf_cogunluk": ad[mod]}})
    (ko.SON / "nitel-ornekler.json").write_text(json.dumps(sonuc, ensure_ascii=False, indent=1), encoding="utf-8")

    out = ["# Nitel panel — test örnekleri (makale için sonradan eklendi)\n",
           f"*Üretim: `varyantlar/K6_makale/nitel_ornek_sec.py` · {time.strftime('%Y-%m-%d %H:%M')} · {time.time() - t0:.1f} s CPU · "
           f"seed {SEED} · deney-gelistirici (K6). Kaynak koşumlar: LLM v1 `{dL.name}`; SF 5 seed (`baseline_setfit-test` s0–s4).*\n",
           "## Ölçüt (betikte sabit, seçimden önce yazıldı)\n", "```text", OLCUT.rstrip(), "```\n",
           "## Kategori boyutları (üye sayısı / setteki pay)\n",
           "| set | n | " + " | ".join(f"({k}) {kad}" for k, kad in KATS) + " |", "|---|---|" + "---|" * 4]
    for st in ko.SETLER:
        kb = sonuc["kategori_boyutlari"][st]
        out.append(f"| {ko.SET_AD[st]} | {kb['n_set']} | " + " | ".join(f"{kb[k]['n']} ({100 * kb[k]['pay']:.1f}%)" for k, _ in KATS) + " |")
    out.append("\nKategoriler örtüşebilir (ör. (i) ile (ii)); satır toplamı n'ye eşit olmak zorunda değildir.\n")
    out.append("## Seçilen örnekler (set × kategori başına 1)\n")
    out.append("| set | kat. | test_index | metin (≤200 krk) | gold | LLM ham (p) | LLM kal (p) | SF (doğru seed / 5; çoğunluk) |")
    out.append("|---|---|---|---|---|---|---|---|")
    for e in sonuc["ornekler"]:
        o = e["ornek"]
        if o is None:
            out.append(f"| {ko.SET_AD[e['set']]} | ({e['kategori']}) | — | (kategori boş) | | | | |")
            continue
        metin = o["metin"].replace("|", "\\|")
        out.append(f"| {ko.SET_AD[e['set']]} | ({e['kategori']}) | {o['test_index']} | {metin} | {o['gold']} | "
                   f"{o['llm_ham']} ({o['llm_ham_olasilik']:.2f}) | {o['llm_kal']} ({o['llm_kal_olasilik']:.2f}) | "
                   f"{o['sf_dogru_seed']}/5; {o['sf_cogunluk']} |")
    out.append("\np = kolun etiket kümesinde yeniden normalize edilmiş en yüksek olasılığı (`skorlar` / `skorlar_kal`). "
               "Seçim tohumludur; makalede bu tablodan örnek çıkarılırsa çıkarma gerekçesi yazılmalı, yerine elle örnek konmamalıdır. "
               "Not: manifestte elle işaretlenmiş AG test_index 0 adayı bu ölçütte ayrıcalıklı değildir (yalnız rastgele seçilirse görünür).\n")
    out.append("Lisans notu: AG News ticari olmayan kullanım içindir; alıntılar kısa tutulmuştur (≤200 karakter).\n")
    (ko.SON / "nitel-ornekler.md").write_text("\n".join(out), encoding="utf-8")
    print(json.dumps(sonuc["kategori_boyutlari"], ensure_ascii=False))
    print(f"süre {time.time() - t0:.1f} s")


if __name__ == "__main__":
    main()
