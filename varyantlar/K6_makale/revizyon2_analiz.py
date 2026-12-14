# -*- coding: utf-8 -*-
"""revizyon2_analiz.py — makale için sonradan eklendi (hakem tur 2, plan dışı, BETİMSEL).

Test kilidi açıldıktan SONRA, hakem raporu (makale_workspace/sekiz-etiket-sifir-atis/notes/review.md "# TUR 2") üzerine yazıldı.
Hiçbir seçim/ayar yapılmaz, hiçbir ön-kayıtlı hüküm değişmez. Model çağrısı / eğitim / yeni koşum YOK: yalnız
onbellek/llm0{,_test}/*.npy, runs/*/preds*.jsonl + metrics.json, data/trec/{fewshot_8_seed*,val,test}.jsonl okunur.
revizyon1_analiz.py'nin yardımcıları (onb, val_kosum, val_gold) ve aynı A1/H01 tanımları yeniden kullanılır.

Analizler (review.md madde no):
  A  (T2-0.1)  A1 (aritmetik önsel, softmax/p̄) ve H01 (log-ortalama, s − s̄) sonrası test tahmin dağılımı (çoğunluk payı,
               AG World payı, TV(tahmin, altın)); önsel vektörleri (p̄ ve log-ortalamanın softmax'ı = geometrik önsel) sınıf
               başına, log-uzayda düzeltme genişliği; A1↔H01↔ham arasında değişen tahmin sayısı; doyum (max p ≥ 0.99) payı.
  B  (T2-0.2)  TREC: SetFit eğitim bölmesi D_k (fewshot_8_seed{k}) ABBR ve DESC örneklerinde "What is …", "stand for",
               "mean", "full form/abbreviation" kalıp sayıları; doğrulama ve test DESC kalıp dağılımı; SF-8 testte DESC→ABBR
               atanan örneklerin kalıp dağılımı (seed başına).
  C  (T2-4.3)  tab_ablasyon'daki k'dan bağımsız satırlar (v1 ham, A2 doğrulama, U2000): beş H01 doğrulama koşumunun
               yazdığı değerler özdeş mi → etkin n.
Çıktı: sonuclar/revizyon2-analiz.json, sonuclar/revizyon2-analiz.md
Kullanım (DWS kökünde): $env:PYTHONUTF8="1"; & $PY varyantlar\\K6_makale\\revizyon2_analiz.py
"""
import json
import re
import sys
import time
from pathlib import Path

import numpy as np

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import revizyon1_analiz as r1  # noqa: E402  (main() __main__ korumalı)

k6, oo = r1.k6, r1.oo
SON, DATA = k6.SON, k6.DATA
SETLER = k6.SETLER
ETIKET = "plan-disi-betimsel"
R1J = k6.jread(SON / "revizyon1-analiz.json")

KALIP = {
    "what_is": re.compile(r"^what (is|are|was|were)\b", re.I),
    "what_is_kisa": re.compile(r"^what (is|are|was|were) (an? |the )?\S+( \S+)? \?$", re.I),
    "stand_for": re.compile(r"\bstands? for\b", re.I),
    "mean": re.compile(r"\bmean(s|ing)?\b", re.I),
    "full_form_abbr": re.compile(r"full form|abbreviat|acronym", re.I),
}


def kaliplar(t):
    t = " ".join(t.split())
    return {k: bool(p.search(t)) for k, p in KALIP.items()}


def say(texts):
    out = {k: 0 for k in KALIP}
    for t in texts:
        for k, v in kaliplar(t).items():
            out[k] += int(v)
    out["n"] = len(texts)
    return out


def dagilim(p, K):
    return (np.bincount(p, minlength=K) / len(p)).tolist()


def tv(q, g):
    return float(0.5 * np.abs(np.asarray(q) - np.asarray(g)).sum())


def main():
    t0 = time.time()
    G, _ = k6.gecerli()
    OUT = {"_uretim": {"betik": "varyantlar/K6_makale/revizyon2_analiz.py", "etiket": ETIKET,
                       "beyan": "makale için sonradan eklendi — hakem tur 2, plan dışı betimsel; test kilidi açıldıktan sonra; "
                                "seçim/ayar yok; ön-kayıtlı hükümler değişmez; model çağrısı yok", "tarih": time.strftime("%Y-%m-%d %H:%M")}}
    kontrol = []

    # ======================================================== A. A1 vs H01 test tahmin dağılımı + önsel vektörleri
    A = {"tanim": "ham: argmax s; H01: argmax s − ort_{U400_k} s (log-ortalama; = softmax(s)/g, g = softmax(ort s) geometrik önsel); "
                  "A1: argmax softmax(s)/p̄, p̄ = ort_{U400_k} softmax(s) (aritmetik önsel, ≈BC). Düzeltme genişliği = max_c log(önsel_c) − "
                  "min_c log(önsel_c) [nat]: tahmini bir sınıftan ötekine çevirebilecek en büyük log-oran kayması. Doyum: max_c softmax ≥ 0.99.",
         "set": {}}
    for st in SETLER:
        ad = k6.sinif_adlari(st)
        St, it = r1.onb("llm0_test", st, "test")
        Su, iu = r1.onb("llm0", st, "u2000")
        gold = np.array([r["gold"] for r in k6.preds(G[("baseline_setfit-test", 0)], st)])
        assert len(gold) == len(St) and it == list(range(len(it)))
        K = St.shape[1]
        upos = {u: j for j, u in enumerate(iu)}
        Pt = oo.softmax_satir(St)
        p_ham = St.argmax(1)
        g_or = dagilim(gold, K)
        rk = {"sinif": ad, "n_test": int(len(gold)), "altin_oran": g_or,
              "ham": {"oran": dagilim(p_ham, K), "acc": float((p_ham == gold).mean())},
              "doyum_test_max_p_ge_099": float((Pt.max(1) >= 0.99).mean()),
              "doyum_test_max_p_ge_0999": float((Pt.max(1) >= 0.999).mean()),
              "k": {}}
        rk["ham"]["cogunluk"] = max(rk["ham"]["oran"]); rk["ham"]["cogunluk_sinif"] = ad[int(np.argmax(rk["ham"]["oran"]))]
        rk["ham"]["tv"] = tv(rk["ham"]["oran"], g_or)
        a1acc = []
        for k in range(5):
            rows = [upos[u] for u in oo.u_alt_kume(k) if u in upos]
            Sk = Su[rows]
            b = Sk.mean(0)
            Pu = oo.softmax_satir(Sk)
            pbar = Pu.mean(0)
            geo = oo.softmax_satir(b[None, :])[0]
            p_h01 = (St - b).argmax(1)
            p_a1 = (Pt / pbar).argmax(1)
            # yeniden üretim: H01 = run preds; A1 doğruluğu = revizyon1 B
            ph_run = np.array([r["pred"] for r in k6.preds(G[("H01_llm_kalib_u400-test", k)], st)])
            assert np.array_equal(ph_run, p_h01), f"H01 test yeniden üretilemedi {st} k={k}"
            kontrol.append(("H01 test preds", st, k, 0.0))
            a1acc.append(float((p_a1 == gold).mean()))
            # H01 tahmini geometrik önselle de aynı (s − b ≡ log softmax(s) − log g + sabit)
            assert np.array_equal(p_h01, (np.log(Pt) - np.log(geo)).argmax(1))
            d = {}
            for ad_, p in (("H01", p_h01), ("A1", p_a1)):
                q = dagilim(p, K)
                d[ad_] = {"oran": q, "cogunluk": max(q), "cogunluk_sinif": ad[int(np.argmax(q))], "tv": tv(q, g_or),
                          "acc": float((p == gold).mean())}
            d["onsel_aritmetik"] = pbar.tolist()
            d["onsel_geometrik"] = geo.tolist()
            d["genislik_aritmetik_nat"] = float(np.log(pbar).max() - np.log(pbar).min())
            d["genislik_geometrik_nat"] = float(np.log(geo).max() - np.log(geo).min())
            d["degisen_A1_H01"] = int((p_a1 != p_h01).sum())
            d["degisen_A1_ham"] = int((p_a1 != p_ham).sum())
            d["degisen_H01_ham"] = int((p_h01 != p_ham).sum())
            flip = p_h01 != p_ham
            d["H01_cevirdigi_icinde_A1_de_ceviren_pay"] = float((p_a1[flip] != p_ham[flip]).mean()) if flip.any() else None
            d["A1_esit_ham_pay"] = float((p_a1 == p_ham).mean())
            d["doyum_U400_max_p_ge_099"] = float((Pu.max(1) >= 0.99).mean())
            rk["k"][f"k{k}"] = d
        ref = R1J["B_A1_A2_test"]["set"][st]["A1_test_ort"]
        fark = abs(float(np.mean(a1acc)) - ref); kontrol.append(("A1 test acc = R1B", st, -1, fark))
        assert fark < 1e-12, (st, np.mean(a1acc), ref)
        # 5 alt küme ortalaması
        ks = [rk["k"][f"k{k}"] for k in range(5)]
        ort = {}
        for ad_ in ("H01", "A1"):
            ort[ad_] = {"oran": np.mean([x[ad_]["oran"] for x in ks], 0).tolist(),
                        "cogunluk": float(np.mean([x[ad_]["cogunluk"] for x in ks])),
                        "cogunluk_std": float(np.std([x[ad_]["cogunluk"] for x in ks], ddof=1)),
                        "cogunluk_sinif_k": [x[ad_]["cogunluk_sinif"] for x in ks],
                        "tv": float(np.mean([x[ad_]["tv"] for x in ks])), "acc": float(np.mean([x[ad_]["acc"] for x in ks]))}
        for fld in ("genislik_aritmetik_nat", "genislik_geometrik_nat", "degisen_A1_H01", "degisen_A1_ham", "degisen_H01_ham",
                    "H01_cevirdigi_icinde_A1_de_ceviren_pay", "A1_esit_ham_pay", "doyum_U400_max_p_ge_099"):
            ort[fld] = float(np.mean([x[fld] for x in ks]))
        ort["onsel_aritmetik"] = np.mean([x["onsel_aritmetik"] for x in ks], 0).tolist()
        ort["onsel_geometrik"] = np.mean([x["onsel_geometrik"] for x in ks], 0).tolist()
        ort["degisen_A1_H01_pay"] = ort["degisen_A1_H01"] / len(gold)
        rk["ort5"] = ort
        A["set"][st] = rk
    OUT["A_A1_dagilim"] = A

    # ======================================================== B. TREC D_k kalıpları
    lab = k6.jread(DATA / "trec" / "labels.json")
    ABBR, DESC = 2, 0
    assert lab["2"] == "abbreviation" and lab["0"].startswith("description")
    Bq = {"kalip_tanimi": {k: p.pattern for k, p in KALIP.items()}, "Dk": {}, "val_desc": None, "test_desc": None,
          "sf_test_desc_abbr": {}}
    for k in range(5):
        fs = k6.jl(DATA / "trec" / f"fewshot_8_seed{k}.jsonl")
        assert len(fs) == 48
        ab = [r["text"] for r in fs if r["label"] == ABBR]; de = [r["text"] for r in fs if r["label"] == DESC]
        assert len(ab) == 8 and len(de) == 8
        Bq["Dk"][f"s{k}"] = {"ABBR": say(ab), "DESC": say(de), "ABBR_metin": ab, "DESC_metin": de,
                             "tum48": say([r["text"] for r in fs])}
    val = k6.jl(DATA / "trec" / "val.jsonl")
    test = k6.jl(DATA / "trec" / "test.jsonl")
    Bq["val_desc"] = say([r["text"] for r in val if r["label"] == DESC])
    Bq["val_abbr"] = say([r["text"] for r in val if r["label"] == ABBR])
    Bq["test_desc"] = say([r["text"] for r in test if r["label"] == DESC])
    Bq["test_abbr"] = say([r["text"] for r in test if r["label"] == ABBR])
    # SF-8 test: DESC altınlarının ABBR'ye atananları, kalıba göre; DESC recall kalıp içi/dışı
    tmet = [r["text"] for r in test]
    for k in range(5):
        R = k6.preds(G[("baseline_setfit-test", k)], "trec")
        p = np.array([r["pred"] for r in R]); g = np.array([r["gold"] for r in R])
        assert [r["label"] for r in test] == g.tolist(), "test.jsonl sırası preds test_index ile aynı değil"
        wi = np.array([kaliplar(t)["what_is"] for t in tmet])
        dm = g == DESC
        ref = R1J["C_trec_mekanizma"]["iii_sf_trec_sinif_recall"]["desc_tahmin_dagilimi_test"][f"s{k}"][2]
        n_da = int(((p == ABBR) & dm).sum()); assert n_da == ref, (k, n_da, ref)
        Bq["sf_test_desc_abbr"][f"s{k}"] = {
            "desc_to_abbr": n_da, "desc_to_abbr_what_is": int(((p == ABBR) & dm & wi).sum()),
            "desc_n_what_is": int((dm & wi).sum()), "desc_n_diger": int((dm & ~wi).sum()),
            "desc_recall_what_is": float((p[dm & wi] == DESC).mean()), "desc_recall_diger": float((p[dm & ~wi] == DESC).mean()),
            "abbr_tahmin_toplam": int((p == ABBR).sum())}
    # SF-8 doğrulama: aynı döküm (val'de çöküş yok)
    SFV = r1.val_kosum("baseline_setfit", "k3-baseline-v2")
    vmet = [r["text"] for r in val]
    wiv = np.array([kaliplar(t)["what_is"] for t in vmet])
    Bq["sf_val_desc_abbr"] = {}
    for k, d, m_ in SFV:
        Rv = k6.jl(d / "preds_trec.jsonl"); pv = np.array([r["pred"] for r in Rv]); gv = np.array([r["gold"] for r in Rv])
        assert gv.tolist() == [r["label"] for r in val]
        dm = gv == DESC
        Bq["sf_val_desc_abbr"][f"s{k}"] = {"desc_to_abbr": int(((pv == ABBR) & dm).sum()),
                                           "desc_to_abbr_what_is": int(((pv == ABBR) & dm & wiv).sum()),
                                           "desc_recall_what_is": float((pv[dm & wiv] == DESC).mean()),
                                           "desc_recall_diger": float((pv[dm & ~wiv] == DESC).mean())}
    OUT["B_trec_Dk_kalip"] = Bq

    # ======================================================== C. tab_ablasyon etkin n
    H01VAL = r1.val_kosum("H01_llm_kalib_u400", "tur1")
    assert [s for s, _, _ in H01VAL] == [0, 1, 2, 3, 4]
    Cq = {}
    # kalibre.py:90 (ham), :93 (A2, Scf k'dan bağımsız), :103-104 (U2000 = önbelleğin tüm satırları)
    for ad_, anahtar in (("ham_ort", "val_acc_ham_{}"), ("abl_icerikserbest", "abl_icerikserbest_val_acc_{}"),
                         ("abl_u2000", "abl_u2000_val_acc_{}")):
        degerler = {st: [H01VAL[k][2][anahtar.format(st)] for k in range(5)] for st in SETLER}
        ozdes = all(max(v) - min(v) == 0 for v in degerler.values())
        Cq[ad_] = {"anahtar": anahtar, "degerler": degerler, "ozdes": ozdes, "etkin_n": 1 if ozdes else 5}
    OUT["C_ablasyon_etkin_n"] = Cq

    OUT["_kontroller"] = {"n": len(kontrol), "max_fark": max(f for *_, f in kontrol)}
    OUT["_uretim"]["sure_sn"] = round(time.time() - t0, 1)
    (SON / "revizyon2-analiz.json").write_text(json.dumps(OUT, ensure_ascii=False, indent=1), encoding="utf-8")
    md_yaz(OUT)
    print(f"tamam: {OUT['_uretim']['sure_sn']} s; {len(kontrol)} kontrol, max fark {OUT['_kontroller']['max_fark']:.1e}")


def md_yaz(O):
    L = ["# Revizyon 2 analizleri (hakem tur 2) — PLAN DIŞI, BETİMSEL", "",
         f"*Üretim: `varyantlar/K6_makale/revizyon2_analiz.py` · {O['_uretim']['tarih']} · {O['_uretim']['sure_sn']} s CPU. "
         "Model çağrısı yok; seçim/ayar yok. Yeniden-üretim kontrolleri: "
         f"{O['_kontroller']['n']}, max |fark| = {O['_kontroller']['max_fark']:.1e}.*", ""]
    A = O["A_A1_dagilim"]
    L += ["## A. A1 (aritmetik) vs H01 (log-ortalama): test tahmin dağılımı ve önsel", "", A["tanim"], "",
          "| set | ham çoğunluk (sınıf) | H01 çoğunluk | A1 çoğunluk (sınıf, k0..k4) | TV ham / H01 / A1 | acc ham / H01 / A1 | "
          "genişlik aritm. / geom. [nat] | değişen A1↔H01 (pay) | A1 = ham pay | doyum test ≥0.99 |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for st, r in A["set"].items():
        o = r["ort5"]
        L.append(f"| {st} | {r['ham']['cogunluk']:.3f} ({r['ham']['cogunluk_sinif']}) | {o['H01']['cogunluk']:.3f} | "
                 f"{o['A1']['cogunluk']:.3f} ({','.join(o['A1']['cogunluk_sinif_k'])}) | {r['ham']['tv']:.3f} / {o['H01']['tv']:.3f} / "
                 f"{o['A1']['tv']:.3f} | {100*r['ham']['acc']:.2f} / {100*o['H01']['acc']:.2f} / {100*o['A1']['acc']:.2f} | "
                 f"{o['genislik_aritmetik_nat']:.2f} / {o['genislik_geometrik_nat']:.2f} | {o['degisen_A1_H01']:.0f} ({o['degisen_A1_H01_pay']:.3f}) | "
                 f"{o['A1_esit_ham_pay']:.3f} | {r['doyum_test_max_p_ge_099']:.3f} |")
    L += ["", "Sınıf başı önsel (5 alt küme ort.) ve tahmin oranı:"]
    for st, r in A["set"].items():
        o = r["ort5"]
        L.append(f"- {st} ({', '.join(r['sinif'])}): p̄ aritm. " + ", ".join(f"{x:.3f}" for x in o["onsel_aritmetik"]) +
                 " · geom. " + ", ".join(f"{x:.3f}" for x in o["onsel_geometrik"]) +
                 " · tahmin ham " + ", ".join(f"{x:.3f}" for x in r["ham"]["oran"]) +
                 " · H01 " + ", ".join(f"{x:.3f}" for x in o["H01"]["oran"]) + " · A1 " + ", ".join(f"{x:.3f}" for x in o["A1"]["oran"]) +
                 " · altın " + ", ".join(f"{x:.3f}" for x in r["altin_oran"]))
    B = O["B_trec_Dk_kalip"]
    L += ["", "## B. TREC D_k kalıpları", "", "Kalıplar: " + "; ".join(f"`{k}` = `{v}`" for k, v in B["kalip_tanimi"].items()), "",
          "| seed | ABBR what_is | ABBR what_is_kisa | ABBR stand_for | ABBR mean | ABBR full_form | DESC what_is | DESC what_is_kisa | "
          "SF test DESC→ABBR | …bunların what_is olanı | DESC recall what_is / diğer (test) |", "|---" * 11 + "|"]
    for k in range(5):
        a, d, s = B["Dk"][f"s{k}"]["ABBR"], B["Dk"][f"s{k}"]["DESC"], B["sf_test_desc_abbr"][f"s{k}"]
        L.append(f"| s{k} | {a['what_is']} | {a['what_is_kisa']} | {a['stand_for']} | {a['mean']} | {a['full_form_abbr']} | "
                 f"{d['what_is']} | {d['what_is_kisa']} | {s['desc_to_abbr']} | {s['desc_to_abbr_what_is']} | "
                 f"{s['desc_recall_what_is']:.2f} / {s['desc_recall_diger']:.2f} |")
    for nm in ("val_desc", "test_desc", "val_abbr", "test_abbr"):
        x = B[nm]
        L.append(f"- {nm}: n={x['n']}, " + ", ".join(f"{k} {x[k]} ({x[k]/x['n']:.2f})" for k in KALIP))
    L += ["", "SF-8 doğrulama DESC→ABBR (what_is olanı) ve DESC recall what_is / diğer: " +
          "; ".join(f"{k}: {v['desc_to_abbr']} ({v['desc_to_abbr_what_is']}), {v['desc_recall_what_is']:.2f} / {v['desc_recall_diger']:.2f}"
                    for k, v in B["sf_val_desc_abbr"].items()), "", "D_k ABBR metinleri:"]
    for k in range(5):
        L.append(f"- s{k}: " + " | ".join(B["Dk"][f"s{k}"]["ABBR_metin"]))
    L += ["", "D_k DESC metinleri:"]
    for k in range(5):
        L.append(f"- s{k}: " + " | ".join(B["Dk"][f"s{k}"]["DESC_metin"]))
    C = O["C_ablasyon_etkin_n"]
    L += ["", "## C. tab_ablasyon etkin n", ""]
    for ad_, c in C.items():
        L.append(f"- {ad_}: özdeş={c['ozdes']} → etkin n={c['etkin_n']} ({c['anahtar']})")
    (SON / "revizyon2-analiz.md").write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
