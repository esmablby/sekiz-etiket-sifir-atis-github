# -*- coding: utf-8 -*-
"""hata_kirilim_test.py — TEST hata kırılımı: ham vs kalibre vs SF (makale için sonradan eklendi — deney-gelistirici, K6).

Girdi: 20 geçerli test koşumunun (k5_analiz tanımı) runs/*/preds_test_<set>.jsonl dosyaları + metrics.json.
Çıktı: sonuclar/hata-kirilim-test.csv, sonuclar/hata-kirilim-test.md, sonuclar/hata-kirilim-test-karisiklik.json.
Model çağrısı yok, yeni koşum yok, seçim/ayar yok.

Birimler (değerlendirme kümeleri): sst2, cr, trec, agnews (tam 7600), agnews_alt1000 (k5 alt1000 indeksleri).
v2–v5 şablonlarında AG yalnız alt1000'de puanlandığı için o kollarda 'agnews' birimi yoktur.
Çok birimli kollar (SF-8 / H03: 5 seed; H01: 5 alt küme) için her metrik birim başına hesaplanıp ortalanır (std ddof=1).
Karışıklık matrisi: satır = gold, sütun = tahmin; çok birimlilerde birimler arası ortalama sayım.

Kullanım: $PY varyantlar/K6_makale/hata_kirilim_test.py
"""
import csv
import json
import math
import time

import numpy as np

import k6_ortak as ko

METRIK_ANAHTAR = {"acc": "acc", "cogunluk_orani": "cogunluk_orani", "tv": "tv", "tahmin_entropi": "tahmin_entropi"}
KOL_SIRA = ["SF-8", "H03", "H01_kal", "v1_ham", "v1_kal", "v2_ham", "v2_kal", "v3_ham", "v3_kal",
            "v4_ham", "v4_kal", "v5_ham", "v5_kal"]
KOL_ACIKLAMA = {"SF-8": "SetFit 8-shot (5 seed ort.)", "H03": "H03 sıfır-etiket damıtma (5 seed ort.)",
                "H01_kal": "H01 kalibre U400_k (5 alt küme ort.)", "v1_ham": "LLM v1 ham", "v1_kal": "LLM v1 kalibre U0[:100]",
                **{f"v{i}_{t}": f"LLM v{i} {'ham' if t == 'ham' else 'kalibre U0[:100]'}" + (" [oracle-şablon]" if i == 5 else "")
                   for i in range(2, 6) for t in ("ham", "kal")}}


def birim_metrik(g, p, K):
    n = len(g)
    say_p = np.bincount(p, minlength=K)[:K]; say_g = np.bincount(g, minlength=K)[:K]
    ps = say_p / n; gs = say_g / n
    ent = -sum(x * math.log(x) for x in ps if x > 0) / math.log(K)
    rec = [float((p[g == c] == c).mean()) if (g == c).any() else float("nan") for c in range(K)]
    cm = np.zeros((K, K), dtype=float)
    np.add.at(cm, (g, p), 1)
    return {"acc": float((g == p).mean()), "cogunluk_orani": float(ps.max()), "cogunluk_sinif": int(ps.argmax()),
            "tv": float(0.5 * np.abs(ps - gs).sum()), "tahmin_entropi": float(ent),
            "recall": rec, "pred_oran": ps.tolist(), "gold_oran": gs.tolist(), "cm": cm, "n": n}


def main():
    t0 = time.time()
    G, dislanan = ko.gecerli()
    assert len(G) == 20, f"geçerli test koşumu 20 değil: {len(G)}"
    ALT = ko.alt1000()
    KOL = ko.kollar(G)
    cache = {}

    def oku(d, st):
        if (d, st) not in cache:
            cache[(d, st)] = ko.preds(d, st)
        return cache[(d, st)]

    SON = {}       # SON[kol][birim] -> list of birim_metrik
    capraz = []    # (kol, run, birim, metrik, metrics_anahtar, metrics_deger, preds_deger, fark)
    eksik_anahtar = []
    for kol in KOL_SIRA:
        SON[kol] = {}
        for (d, alan, on) in KOL[kol]:
            m = ko.jread(d / "metrics.json")
            for st in ko.SETLER:
                R = oku(d, st)
                K = len(ko.sinif_adlari(st))
                ti = np.array([r["test_index"] for r in R])
                g = np.array([r["gold"] for r in R], dtype=int)
                p = np.array([r[alan] for r in R], dtype=int)
                birimler = []
                if st == "agnews":
                    if len(R) == 7600:
                        assert np.array_equal(ti, np.arange(7600))
                        birimler.append(("agnews", g, p, f"_{st}"))
                        birimler.append(("agnews_alt1000", g[ALT], p[ALT], f"_{st}_alt1000"))
                    else:
                        assert np.array_equal(ti, ALT), f"{d.name}: AG alt1000 indeksi uyuşmuyor"
                        birimler.append(("agnews_alt1000", g, p, f"_{st}_alt1000"))
                else:
                    assert np.array_equal(ti, np.arange(len(R)))
                    birimler.append((st, g, p, f"_{st}"))
                for (b, gg, pp, sonek) in birimler:
                    bm = birim_metrik(gg, pp, K)
                    SON[kol].setdefault(b, []).append(bm)
                    for mk in METRIK_ANAHTAR:
                        key = f"{on}{mk}{sonek}"
                        if key in m:
                            capraz.append((kol, d.name, b, mk, key, float(m[key]), bm[mk], abs(float(m[key]) - bm[mk])))
                        else:
                            eksik_anahtar.append((kol, d.name, b, key))

    # ---------------- CSV (uzun biçim)
    BIRIM_SIRA = ["sst2", "cr", "trec", "agnews", "agnews_alt1000"]
    rows = []
    KM = {}
    for kol in KOL_SIRA:
        for b in BIRIM_SIRA:
            if b not in SON[kol]:
                continue
            L = SON[kol][b]; st = "agnews" if b.startswith("agnews") else b
            ad = ko.sinif_adlari(st); K = len(ad); nb = len(L)

            def agg(vals):
                a = np.array(vals, dtype=float)
                return float(a.mean()), (float(a.std(ddof=1)) if len(a) > 1 else None)
            olcek = "alt1000" if b == "agnews_alt1000" else ("tam" if b == "agnews" else "her_ikisi")
            for mk in ["acc", "cogunluk_orani", "tv", "tahmin_entropi"]:
                mu, sd = agg([x[mk] for x in L])
                rows.append([olcek, b, kol, nb, mk, "", "", mu, sd, L[0]["n"]])
            cs = [x["cogunluk_sinif"] for x in L]
            rows.append([olcek, b, kol, nb, "cogunluk_sinif_mod", max(set(cs), key=cs.count), ad[max(set(cs), key=cs.count)],
                         float(cs.count(max(set(cs), key=cs.count))) / nb, None, L[0]["n"]])
            for c in range(K):
                for mk in ["recall", "pred_oran", "gold_oran"]:
                    mu, sd = agg([x[mk][c] for x in L])
                    rows.append([olcek, b, kol, nb, mk, c, ad[c], mu, sd, int(L[0]["gold_oran"][c] * L[0]["n"] + 0.5)])
            cm = np.mean([x["cm"] for x in L], axis=0)
            KM[f"{kol}|{b}"] = {"kol": kol, "birim": b, "n_birim": nb, "sinif_ad": ad, "satir_gold_sutun_tahmin": cm.round(3).tolist()}
    with open(ko.SON / "hata-kirilim-test.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["olcek", "birim", "kol", "n_birim", "metrik", "sinif", "sinif_ad", "deger", "std", "n"])
        for r in rows:
            w.writerow([("" if x is None else (f"{x:.6f}" if isinstance(x, float) else x)) for x in r])
    (ko.SON / "hata-kirilim-test-karisiklik.json").write_text(json.dumps(
        {"_uretim": {"betik": "varyantlar/K6_makale/hata_kirilim_test.py", "tarih": time.strftime("%Y-%m-%d %H:%M"),
                     "not": "makale için sonradan eklendi; satır=gold, sütun=tahmin; çok birimli kollarda ortalama sayım"},
         "matrisler": KM}, ensure_ascii=False, indent=1), encoding="utf-8")

    # ---------------- çapraz doğrulama
    def cmax(filtre):
        L = [c for c in capraz if filtre(c)]
        return (max(c[7] for c in L) if L else None), len(L)
    cap_ozet = {}
    for mk in METRIK_ANAHTAR:
        cap_ozet[mk] = cmax(lambda c, mk=mk: c[3] == mk)
    tum_max = max(c[7] for c in capraz)
    # TREC recall ↔ k5-test-sonuc.json EK_trec_karisim
    K5J = ko.jread(ko.SON / "k5-test-sonuc.json")
    ad_map = {"SF-8": "SF-8", "H03": "H03", "H01_kal": "H01", **{k: k for k in KOL_SIRA if k.startswith("v")}}
    trec_fark = []
    for kol in KOL_SIRA:
        ref = K5J["EK_trec_karisim"]["satir"].get(ad_map[kol])
        if ref is None:
            continue
        mine = np.mean([x["recall"] for x in SON[kol]["trec"]], axis=0)
        trec_fark.append((kol, float(np.max(np.abs(mine - np.array(ref["recall_test"]))))))
    # manifestteki özet sayılar (software_manifest.md "Makale için olası eksikler" (a))
    v1h = SON["v1_ham"]["agnews"][0]; v1k = SON["v1_kal"]["agnews"][0]
    manifest_sayi = [("v1 ham AG çoğunluk oranı", 0.619, v1h["cogunluk_orani"]), ("v1 kal AG çoğunluk oranı", 0.285, v1k["cogunluk_orani"]),
                     ("v1 ham AG TV", 0.369, v1h["tv"]), ("v1 kal AG TV", 0.068, v1k["tv"])]

    # ---------------- MD
    def f3(x):
        return "—" if x is None or (isinstance(x, float) and math.isnan(x)) else f"{x:.3f}"

    def ms(L, mk, c=None):
        a = np.array([x[mk] if c is None else x[mk][c] for x in L], dtype=float)
        return f"{a.mean():.3f}" + (f"±{a.std(ddof=1):.3f}" if len(a) > 1 else "")
    out = []
    out.append("# Test hata kırılımı — ham vs kalibre vs SetFit (makale için sonradan eklendi)\n")
    out.append(f"*Üretim: `varyantlar/K6_makale/hata_kirilim_test.py` · {time.strftime('%Y-%m-%d %H:%M')} · "
               f"{time.time() - t0:.1f} s CPU · deney-gelistirici (K6, makale-uret Faz 1.5). Model çağrısı yok. "
               "Kaynak: 20 geçerli test koşumunun `preds_test_<set>.jsonl` dosyaları (k5_analiz tanımı: aşama 3, kuyruk k5-test-v2…v5, rc=0).*\n")
    out.append("Tanımlar: recall = sınıf içi doğruluk; tahmin oranı = kolun o sınıfı tahmin etme payı; çoğunluk oranı = en sık tahmin "
               "edilen sınıfın payı; TV = ½·Σ_c |p̂_tahmin(c) − p̂_gold(c)|. Çok birimli kollar (SF-8, H03: 5 seed; H01: 5 alt küme) "
               "birim başına hesaplanıp ortalanır (± = birimler arası std). Kalibre = `pred_kal` (U0[:100] önseli; H01'de U400_k).\n")
    # AG
    agad = ko.sinif_adlari("agnews")
    out.append("## 1. AG News (tam test, n=7600) — 'World' yığılması ve kalibrasyon\n")
    out.append("| kol | acc | çoğunluk oranı (sınıf) | TV(tahmin, gold) | " + " | ".join(f"tahmin oranı {a}" for a in agad) + " | "
               + " | ".join(f"recall {a}" for a in agad) + " |")
    out.append("|---|---|---|---|" + "---|" * (2 * len(agad)))
    for kol in ["SF-8", "H03", "H01_kal", "v1_ham", "v1_kal"]:
        L = SON[kol]["agnews"]; cs = [x["cogunluk_sinif"] for x in L]; mod = max(set(cs), key=cs.count)
        out.append(f"| {KOL_ACIKLAMA[kol]} | {ms(L, 'acc')} | {ms(L, 'cogunluk_orani')} ({agad[mod]}{'' if len(set(cs)) == 1 else f', {cs.count(mod)}/{len(cs)}'}) | "
                   f"{ms(L, 'tv')} | " + " | ".join(ms(L, "pred_oran", c) for c in range(4)) + " | "
                   + " | ".join(ms(L, "recall", c) for c in range(4)) + " |")
    out.append(f"| (gold oranı) | | | | " + " | ".join(f"{x:.3f}" for x in SON['v1_ham']['agnews'][0]['gold_oran']) + " | | | | |\n")
    out.append(f"Ham → kalibre (v1): World tahmin oranı {v1h['pred_oran'][0]:.3f} → {v1k['pred_oran'][0]:.3f}; çoğunluk oranı "
               f"{v1h['cogunluk_orani']:.3f} → {v1k['cogunluk_orani']:.3f}; TV {v1h['tv']:.3f} → {v1k['tv']:.3f}; "
               f"acc {v1h['acc']:.3f} → {v1k['acc']:.3f}. Recall: World {v1h['recall'][0]:.3f} → {v1k['recall'][0]:.3f}, "
               + ", ".join(f"{agad[c]} {v1h['recall'][c]:.3f} → {v1k['recall'][c]:.3f}" for c in range(1, 4)) + ".\n")
    out.append("### 1b. AG News alt1000 (n=1000) — 5 şablon ham/kalibre (v2–v5 yalnız bu ölçekte puanlandı)\n")
    out.append("| kol | acc | çoğunluk oranı (sınıf) | TV | " + " | ".join(f"tahmin {a}" for a in agad) + " |")
    out.append("|---|---|---|---|" + "---|" * 4)
    for kol in KOL_SIRA:
        L = SON[kol]["agnews_alt1000"]; cs = [x["cogunluk_sinif"] for x in L]; mod = max(set(cs), key=cs.count)
        out.append(f"| {KOL_ACIKLAMA[kol]} | {ms(L, 'acc')} | {ms(L, 'cogunluk_orani')} ({agad[mod]}) | {ms(L, 'tv')} | "
                   + " | ".join(ms(L, "pred_oran", c) for c in range(4)) + " |")
    out.append("")
    # TREC
    tad = ko.sinif_adlari("trec")
    out.append("## 2. TREC-6 (test, n=500) — sınıf başı recall ve tahmin oranı\n")
    g0 = SON["v1_ham"]["trec"][0]["gold_oran"]
    out.append("Gold oranı: " + ", ".join(f"{tad[c]} {g0[c]:.3f} (n={int(round(g0[c] * 500))})" for c in range(6))
               + ". ABBR n=9: sınıf düzeyinde yorumlanamaz.\n")
    out.append("| kol | acc | çoğunluk (sınıf) | TV | " + " | ".join(f"recall {a}" for a in tad) + " | " + " | ".join(f"tahmin {a}" for a in tad) + " |")
    out.append("|---|---|---|---|" + "---|" * 12)
    for kol in KOL_SIRA:
        L = SON[kol]["trec"]; cs = [x["cogunluk_sinif"] for x in L]; mod = max(set(cs), key=cs.count)
        out.append(f"| {KOL_ACIKLAMA[kol]} | {ms(L, 'acc')} | {ms(L, 'cogunluk_orani')} ({tad[mod]}) | {ms(L, 'tv')} | "
                   + " | ".join(ms(L, "recall", c) for c in range(6)) + " | " + " | ".join(f"{np.mean([x['pred_oran'][c] for x in L]):.3f}" for c in range(6)) + " |")
    out.append("")
    # SST-2 / CR
    out.append("## 3. SST-2 ve CR (ikili) — özet\n")
    out.append("| kol | SST-2 acc | SST-2 çoğunluk | SST-2 TV | SST-2 recall neg/pos | CR acc | CR çoğunluk | CR TV | CR recall neg/pos |")
    out.append("|---|---|---|---|---|---|---|---|---|")
    for kol in KOL_SIRA:
        cells = []
        for st in ["sst2", "cr"]:
            L = SON[kol][st]
            cells += [ms(L, "acc"), ms(L, "cogunluk_orani"), ms(L, "tv"), f"{np.mean([x['recall'][0] for x in L]):.3f}/{np.mean([x['recall'][1] for x in L]):.3f}"]
        out.append(f"| {KOL_ACIKLAMA[kol]} | " + " | ".join(cells) + " |")
    out.append("")
    # karışıklık matrisleri
    out.append("## 4. Karışıklık matrisleri (satır = gold, sütun = tahmin; SF-8 için 5 seed ortalama sayım)\n")
    for b, kl in [("agnews", ["v1_ham", "v1_kal", "H01_kal", "SF-8"]), ("trec", ["v1_ham", "v1_kal", "SF-8", "H03"])]:
        ad = ko.sinif_adlari(b)
        for kol in kl:
            M = KM[f"{kol}|{b}"]["satir_gold_sutun_tahmin"]
            out.append(f"**{ko.SET_AD[b]} — {KOL_ACIKLAMA[kol]}**\n")
            out.append("| gold \\ tahmin | " + " | ".join(ad) + " |")
            out.append("|---|" + "---|" * len(ad))
            for i, r in enumerate(M):
                out.append(f"| {ad[i]} | " + " | ".join((f"{x:.0f}" if abs(x - round(x)) < 1e-9 else f"{x:.1f}") for x in r) + " |")
            out.append("")
    out.append("Tüm kollar × birimler için matrisler: `sonuclar/hata-kirilim-test-karisiklik.json`.\n")
    # çapraz doğrulama
    out.append("## 5. Çapraz doğrulama\n")
    out.append(f"**(a) preds'ten yeniden hesap ↔ her koşumun `metrics.json`'u** (anahtar = önek + metrik + `_<set>` ya da `_agnews_alt1000`; "
               f"önek `test_` ham/SF/H03/H01-kalibre, `kal_test_` LLM kalibre). Toplam {len(capraz)} karşılaştırma, max |fark| = {tum_max:.2e}.\n")
    out.append("| metrik | n karşılaştırma | max |fark| |")
    out.append("|---|---|---|")
    for mk, (mx, n) in cap_ozet.items():
        out.append(f"| {mk} | {n} | {('—' if mx is None else f'{mx:.2e}')} |")
    out.append(f"\nmetrics.json'da bulunmayan anahtar sayısı: {len(eksik_anahtar)} (örn. v1/SF/H01'de `*_cogunluk_orani_agnews_alt1000`, "
               "`*_tv_agnews_alt1000` yazılmamış; bu birimler yalnız preds'ten hesaplanır).\n")
    out.append("**(b) TREC recall ↔ `k5-test-sonuc.json` → `EK_trec_karisim.satir[*].recall_test`:** "
               + ", ".join(f"{k} {v:.1e}" for k, v in trec_fark) + f" (max {max(v for _, v in trec_fark):.1e}).\n")
    out.append("**(c) Manifestteki özet sayılar** (`evidence/software_manifest.md`, 'Makale için olası eksikler' (a)):\n")
    out.append("| büyüklük | manifest (3 hane) | bu betik | fark |")
    out.append("|---|---|---|---|")
    for ad_, ref, val in manifest_sayi:
        out.append(f"| {ad_} | {ref:.3f} | {val:.4f} | {val - ref:+.4f} |")
    out.append("\nFarklar yalnız 3 haneli yuvarlamadan; metrics.json değerleriyle birebir (bkz. (a)).\n")
    (ko.SON / "hata-kirilim-test.md").write_text("\n".join(out), encoding="utf-8")
    print(f"satır {len(rows)}, çapraz {len(capraz)} max|fark| {tum_max:.2e}, eksik anahtar {len(eksik_anahtar)}, "
          f"TREC recall max fark {max(v for _, v in trec_fark):.1e}, süre {time.time() - t0:.1f} s")
    for a in manifest_sayi:
        print("  manifest", a)


if __name__ == "__main__":
    main()
