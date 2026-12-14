# -*- coding: utf-8 -*-
"""revizyon1_analiz.py — makale için sonradan eklendi (hakem tur 1, plan dışı, BETİMSEL).

Test kilidi açıldıktan SONRA, hakem raporu (makale_workspace/sekiz-etiket-sifir-atis/notes/review.md) üzerine yazıldı.
Hiçbir seçim/ayar yapılmaz, hiçbir ön-kayıtlı hüküm değişmez; her sayı "plan dışı, betimsel" etiketlidir.
Model çağrısı / eğitim / yeni koşum YOK: yalnız diskteki runs/*/preds*.jsonl, runs/*/.done|metrics.json,
onbellek/llm0{,_pN}{,_test}/*.npy ve sonuclar/k5-test-sonuc.json okunur.

Analizler (şef onaylı, review.md madde no):
  A  (3.1, 4.1)  set düzeyi iki düzeyli bootstrap (seed + örnek): P1, P2, P3b, E_v1kal_tam, E_4sablon_ort_kal, + A1 kolu.
                 k5_analiz.py §EK iki düzeyli yöntemin AYNISI (aynı rng = 20261020, aynı birim sırası, aynı 500'lük
                 bloklar) → set dağılımları k5'in ort düzeyi iki düzeyli bootstrap'ının marjinalleridir; ort P2/P1/P3b GA'sı
                 k5 çıktısını birebir yeniden üretmek zorundadır (assert). Duyarlılık: aynı hesap rng 20261019 ile.
  B  (3.2, 9.2)  A1 (aritmetik önsel, ≈BC: softmax/p̄) ve A2 (içerik-serbest) TESTTE; v1 test log-prob önbelleği.
  C  (0.2, 0.5)  TREC val→test mekanizması: kalibrasyon kazancı val/test; seed std val/test; SF-8 sınıf recall'u seed
                 başına; sınıf karışımı / sınıf-içi ayrıştırması; ham LLM sınıf yığılması val/test.
  D  (0.3)       H01 negatif kontrolün tanımı (n, std, önsel kaynağı) + eşleşik boyda alan-içi önsel karşılaştırması.
  F  (7.4)       tab_ana doğrulama bloğu için test bloğuyla aynı kural: set içi örnek bootstrap %95 GA (SF-8 − kol).
Çıktı: sonuclar/revizyon1-analiz.json, sonuclar/revizyon1-analiz.md
Kullanım (DWS kökünde): $env:PYTHONUTF8="1"; & $PY varyantlar\\K6_makale\\revizyon1_analiz.py
"""
import json
import sys
import time
from pathlib import Path
from statistics import mean, stdev

import numpy as np
from scipy import stats

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "llm_onbellek"))
import k6_ortak as k6  # noqa: E402
import ortak_onbellek as oo  # noqa: E402

WS, RUNS, SON, DATA = k6.WS, k6.RUNS, k6.SON, k6.DATA
OB = WS / "onbellek"
SETLER = k6.SETLER
TAM = ["sst2", "cr", "trec", "agnews"]
ALTB = ["sst2", "cr", "trec", "ag1000"]
BIRIM_SIRA = ["sst2", "cr", "trec", "agnews", "ag1000"]
B = 10000
CH = 500
SEED_K5_IKI = 20261020      # k5_analiz.py: rng2 = default_rng(SEED + 1)
SEED_BRIEF = 20261019       # şef talimatındaki seed → duyarlılık koşusu
SABL14 = ["v1", "v2", "v3", "v4"]
ETIKET = "plan-disi-betimsel"
K5 = k6.jread(SON / "k5-test-sonuc.json")


def p_boot(dist):
    k_le = int((dist <= 0).sum()); k_ge = int((dist >= 0).sum())
    return min(1.0, 2 * min(k_le + 1, k_ge + 1) / (len(dist) + 1))


def ga(dist):
    return [100 * float(np.percentile(dist, 2.5)), 100 * float(np.percentile(dist, 97.5))]


def val_kosum(varyant, kuyruk):
    out = []
    for d in sorted(RUNS.iterdir()):
        c, dn = d / "config.json", d / ".done"
        if not (c.exists() and dn.exists()):
            continue
        cc, jj = k6.jread(c), k6.jread(dn)
        if cc.get("varyant") == varyant and cc.get("kuyruk") == kuyruk and int(cc.get("asama", 0)) == 3 and jj.get("rc") == 0:
            out.append((int(cc["seed"]), d, jj.get("metrics") or k6.jread(d / "metrics.json")))
    out.sort(key=lambda x: x[0])
    return out


def val_gold(st):
    return np.array([int(json.loads(x)["label"]) for x in (DATA / st / "val.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()])


def onb(dz, st, ad):
    S, ix = oo.onbellek_oku(OB / dz, st, ad)
    return np.asarray(S, dtype=float), [int(i) for i in ix]


def main():
    t0 = time.time()
    G, _ = k6.gecerli()
    ALT = k6.alt1000()
    OUT = {"_uretim": {"betik": "varyantlar/K6_makale/revizyon1_analiz.py", "etiket": ETIKET,
                       "beyan": "makale için sonradan eklendi — hakem tur 1, plan dışı betimsel; test kilidi açıldıktan sonra; "
                                "seçim/ayar yok; ön-kayıtlı hükümler değişmez", "tarih": time.strftime("%Y-%m-%d %H:%M"), "B": B}}
    kontrol = []

    # ================================================================ test vektörleri (k5_analiz ile aynı kaynak)
    gold, SF, H03, H01, PRED_H01 = {}, {}, {}, {}, {}
    for k in range(5):
        for v, hedef in (("baseline_setfit-test", SF), ("H03_sifir_etiket_pl8-test", H03), ("H01_llm_kalib_u400-test", H01)):
            d = G[(v, k)]; hedef[k] = {}
            for st in SETLER:
                R = k6.preds(d, st)
                g = np.array([r["gold"] for r in R])
                if st in gold:
                    assert np.array_equal(gold[st], g)
                gold[st] = g
                p = np.array([r["pred"] for r in R])
                hedef[k][st] = (p == g).astype(float)
                if v.startswith("H01"):
                    PRED_H01[(k, st)] = p
            hedef[k]["ag1000"] = hedef[k]["agnews"][ALT]
    gold["ag1000"] = gold["agnews"][ALT]
    LLM = {}
    for v in ["v1", "v2", "v3", "v4", "v5"]:
        d = G[("baseline_llm0-test", 0)] if v == "v1" else G[(f"H05_prompt_{v}-test", 0)]
        LLM[v] = {"ham": {}, "kal": {}, "pred_ham": {}, "d": d}
        for st in SETLER:
            R = k6.preds(d, st)
            g = np.array([r["gold"] for r in R])
            ph = np.array([r["pred"] for r in R]); pk = np.array([r["pred_kal"] for r in R])
            if st == "agnews" and v != "v1":
                assert np.array_equal(g, gold["ag1000"])
                LLM[v]["ham"]["ag1000"] = (ph == g).astype(float); LLM[v]["kal"]["ag1000"] = (pk == g).astype(float)
                continue
            assert np.array_equal(g, gold[st])
            LLM[v]["ham"][st] = (ph == g).astype(float); LLM[v]["kal"][st] = (pk == g).astype(float)
            LLM[v]["pred_ham"][st] = ph
            if st == "agnews":
                LLM[v]["ham"]["ag1000"] = LLM[v]["ham"]["agnews"][ALT]; LLM[v]["kal"]["ag1000"] = LLM[v]["kal"]["agnews"][ALT]

    # ================================================================ B. A1 / A2 testte (v1 önbelleği) + val yeniden üretimi
    H01VAL = val_kosum("H01_llm_kalib_u400", "tur1")
    assert [s for s, _, _ in H01VAL] == [0, 1, 2, 3, 4]
    A1, A2 = {k: {} for k in range(5)}, {}
    A1_val, B_rep = {k: {} for k in range(5)}, {}
    neg = {}
    for st in SETLER:
        St, it = onb("llm0_test", st, "test")
        assert it == list(range(len(it))) and len(it) == len(gold[st]), f"{st}: test önbellek sırası"
        Su, iu = onb("llm0", st, "u2000")
        Sv, iv = onb("llm0", st, "val")
        Scf, _ = onb("llm0", st, "icerikserbest")
        upos = {u: j for j, u in enumerate(iu)}
        gv = val_gold(st)[iv]
        Pt = oo.softmax_satir(St); Pv = oo.softmax_satir(Sv)
        for k in range(5):
            rows = [upos[u] for u in oo.u_alt_kume(k) if u in upos]
            b = Su[rows].mean(0)
            # H01 yeniden üretimi (test): log-ortalama kuralı run preds'iyle birebir
            ph01 = (St - b).argmax(1)
            assert np.array_equal(ph01, PRED_H01[(k, st)]), f"H01 test yeniden üretilemedi {st} k={k}"
            pbar = oo.softmax_satir(Su[rows]).mean(0)
            A1[k][st] = ((Pt / pbar).argmax(1) == gold[st]).astype(float)
            a1v = float(((Pv / pbar).argmax(1) == gv).mean())
            m_ = H01VAL[k][2]
            fark = abs(a1v - m_[f"abl_aritmetik_val_acc_{st}"]); kontrol.append(("A1 val", st, k, fark))
            assert fark < 1e-12, f"A1 val yeniden üretilemedi {st} k={k}: {a1v} vs {m_[f'abl_aritmetik_val_acc_{st}']}"
            A1_val[k][st] = a1v
        cf = St - Scf.mean(0)
        A2[st] = (cf.argmax(1) == gold[st]).astype(float)
        a2v = float(((Sv - Scf.mean(0)).argmax(1) == gv).mean())
        for k in range(5):
            fark = abs(a2v - H01VAL[k][2][f"abl_icerikserbest_val_acc_{st}"]); kontrol.append(("A2 val", st, k, fark))
            assert fark < 1e-12
        B_rep[st] = {"A2_val": a2v, "n_icerikserbest_girdi": int(Scf.shape[0])}
        # ---------------- D. negatif kontrol (yalnız AG)
        if st == "agnews":
            Sn, ixn = onb("llm0", st, "negkontrol_sst2")
            pn_v = (Sv - Sn.mean(0)).argmax(1)
            acc_neg_v = float((pn_v == gv).mean())
            accs_neg_runs = [H01VAL[k][2]["abl_negkontrol_val_acc_agnews"] for k in range(5)]
            for x in accs_neg_runs:
                kontrol.append(("negkontrol val", st, -1, abs(x - acc_neg_v))); assert abs(x - acc_neg_v) < 1e-12
            acc_ham_v = float((Sv.argmax(1) == gv).mean())
            nn = len(ixn)
            # eşleşik boy: alan-içi önsel = AG U bloğu 0'ın ilk nn'i (negatif kontrolle aynı permütasyon konumları)
            perm0 = [int(i) for i in oo.u_permutasyon()[:nn]]
            assert perm0 == ixn, "negatif kontrol indeksleri permütasyonun ilk nn'i değil"
            rows_in = [upos[u] for u in perm0 if u in upos]
            acc_in_es_v = float(((Sv - Su[rows_in].mean(0)).argmax(1) == gv).mean())
            h01_d = [H01VAL[k][2]["h01_delta_agnews"] for k in range(5)]
            h01_acc = [H01VAL[k][2]["h01_val_acc_agnews"] for k in range(5)]
            # test tarafı (betimsel)
            acc_ham_t = float((St.argmax(1) == gold[st]).mean())
            acc_neg_t = float(((St - Sn.mean(0)).argmax(1) == gold[st]).mean())
            acc_in_es_t = float(((St - Su[rows_in].mean(0)).argmax(1) == gold[st]).mean())
            h01_t = [float(H01[k]["agnews"].mean()) for k in range(5)]
            neg = {"onsel_kaynagi": "SST-2 unlabeled_2000, u_permutasyon()[:N] (U bloğu 0'ın ilk N'i); AG prompt'u ile puanlandı",
                   "N_onsel": nn, "k_bagimli_mi": False,
                   "aciklama": "negatif kontrol önseli H01 alt kümesi k'dan bağımsızdır (kalibre.py:97-100, Sn.mean(0) tüm satırlar); "
                               "5 H01 koşumu aynı sayıyı yazar → std 0, etkin n = 1",
                   "val": {"acc_ham": acc_ham_v, "acc_negkontrol": acc_neg_v, "delta_neg_puan": 100 * (acc_neg_v - acc_ham_v),
                           "kosum_degerleri": accs_neg_runs, "kosum_std": float(np.std(accs_neg_runs, ddof=1)), "etkin_n": 1,
                           "h01_alan_ici_U400_delta_puan_ort": 100 * mean(h01_d), "h01_alan_ici_U400_delta_puan_std": 100 * stdev(h01_d),
                           "h01_alan_ici_U400_acc_ort": mean(h01_acc), "h01_n": 5,
                           "alan_ici_esles_N_acc": acc_in_es_v, "alan_ici_esles_N_delta_puan": 100 * (acc_in_es_v - acc_ham_v),
                           "alan_payi_puan_U400": 100 * mean(h01_d) - 100 * (acc_neg_v - acc_ham_v),
                           "alan_payi_puan_esles_N": 100 * (acc_in_es_v - acc_neg_v)},
                   "test": {"acc_ham": acc_ham_t, "acc_negkontrol": acc_neg_t, "delta_neg_puan": 100 * (acc_neg_t - acc_ham_t),
                            "h01_alan_ici_U400_delta_puan_ort": 100 * (mean(h01_t) - acc_ham_t),
                            "alan_ici_esles_N_delta_puan": 100 * (acc_in_es_t - acc_ham_t),
                            "alan_payi_puan_U400": 100 * (mean(h01_t) - acc_neg_t),
                            "alan_payi_puan_esles_N": 100 * (acc_in_es_t - acc_neg_t)}}
    for k in range(5):
        A1[k]["ag1000"] = A1[k]["agnews"][ALT]
    A2["ag1000"] = A2["agnews"][ALT]
    Bres = {"tanim": "A1: ŷ = argmax_c softmax(s(x))_c / p̄_c, p̄ = ort_{u∈U400_k} softmax(s(u)) (kalibre.py:94-95 ile aynı; Zhao 2021 "
                     "diag(p̄)^-1 / Batch Calibration biçimi). A2: ŷ = argmax_c s_c(x) − ort_{i∈{N/A, '', [MASK]}} s_c(i) (kalibre.py:93). "
                     "H01: ŷ = argmax_c s_c(x) − ort_{u∈U400_k} s_c(u).",
            "yeniden_uretim": "H01 test tahminleri 5×4 birimde birebir; A1/A2/negatif kontrol val doğrulukları H01 val koşumlarının "
                              "metrics'iyle birebir (|fark| < 1e-12)", "set": {}}
    for u in TAM + ["ort"]:
        bs = TAM if u == "ort" else [u]
        a1_k = [float(np.mean([A1[k][x].mean() for x in bs])) for k in range(5)]
        h1_k = [float(np.mean([H01[k][x].mean() for x in bs])) for k in range(5)]
        a2 = float(np.mean([A2[x].mean() for x in bs]))
        a1v_k = [float(np.mean([A1_val[k][x] for x in bs])) for k in range(5)]
        h1v_k = [float(np.mean([H01VAL[k][2][f"h01_val_acc_{x}"] for x in bs])) for k in range(5)]
        Bres["set"][u] = {"A1_test_ort": mean(a1_k), "A1_test_std": stdev(a1_k), "H01_test_ort": mean(h1_k),
                          "A1_eksi_H01_test_puan": 100 * (mean(a1_k) - mean(h1_k)),
                          "A1_eksi_H01_test_puan_k": [100 * (a - h) for a, h in zip(a1_k, h1_k)],
                          "A2_test": a2, "A2_eksi_H01_test_puan": 100 * (a2 - mean(h1_k)),
                          "A1_val_ort": mean(a1v_k), "A1_eksi_H01_val_puan": 100 * (mean(a1v_k) - mean(h1v_k)),
                          "A2_val": float(np.mean([B_rep[x]["A2_val"] for x in bs])),
                          "A2_eksi_H01_val_puan": 100 * (float(np.mean([B_rep[x]["A2_val"] for x in bs])) - mean(h1v_k))}
    OUT["B_A1_A2_test"] = Bres

    # ================================================================ A. iki düzeyli bootstrap, set düzeyi
    VEC = {}
    for k in range(5):
        for ad_, D_ in (("SF", SF), ("H03", H03), ("H01", H01), ("A1", A1)):
            VEC[(ad_, k)] = D_[k]
    for v in ["v1", "v2", "v3", "v4"]:
        for t in ("ham", "kal"):
            VEC[(v, t)] = LLM[v][t]
    VEC[("ORT4",)] = {u: np.mean([LLM[v]["kal"][u] for v in SABL14], axis=0) for u in ALTB}
    VEC[("A2",)] = A2
    SFm = {u: np.mean([SF[k][u] for k in range(5)], axis=0) for u in BIRIM_SIRA}
    TANIM = {"P1": ("SF", ("v1", "ham"), TAM), "P2": ("SF", "H01", TAM), "P3b": ("H03", "SF", TAM),
             "E_v1kal_tam": ("SF", ("v1", "kal"), TAM), "E_4sablon_ort_kal": ("SF", ("ORT4",), ALTB),
             "SF_eksi_A1": ("SF", "A1", TAM), "SF_eksi_A2": ("SF", ("A2",), TAM)}

    def iki_duzey(seed):
        rng = np.random.default_rng(seed)
        RM = {}
        for u in BIRIM_SIRA:
            n = len(gold[u]); ilgili = [key for key in VEC if u in VEC[key]]
            out = {key: np.empty(B) for key in ilgili}
            for c0 in range(0, B, CH):
                idx = rng.integers(0, n, size=(min(CH, B - c0), n))
                for key in ilgili:
                    out[key][c0:c0 + idx.shape[0]] = VEC[key][u][idx].mean(1)
            for key in ilgili:
                RM[(key, u)] = out[key]
        SD = rng.integers(0, 5, size=(B, 5))
        W = np.stack([np.bincount(r, minlength=5) for r in SD]) / 5.0

        def kol(ad_, u):
            if ad_ in ("SF", "H03", "H01", "A1"):
                return sum(W[:, k] * RM[((ad_, k), u)] for k in range(5))
            return RM[(ad_, u)]
        R = {}
        for ad_, (a_, b_, bs_) in TANIM.items():
            r = {"birimler": bs_, "set": {}}
            dists = {u: kol(a_, u) - kol(b_, u) for u in bs_}
            dort = np.mean([dists[u] for u in bs_], axis=0)
            r["ort"] = {"ga95_puan": ga(dort), "p_boot": p_boot(dort)}
            for u in bs_:
                r["set"][u] = {"ga95_puan": ga(dists[u]), "p_boot": p_boot(dists[u])}
            R[ad_] = r
        return R

    IKI = iki_duzey(SEED_K5_IKI)
    for ad_ in ("P1", "P2", "P3b"):     # k5 ort düzeyi ile birebir yeniden üretim
        ref = K5["EK_iki_duzey_bootstrap"][ad_]["ga95_puan"]
        fark = max(abs(a - b) for a, b in zip(IKI[ad_]["ort"]["ga95_puan"], ref)); kontrol.append(("iki düzey ort", ad_, -1, fark))
        assert fark < 1e-9, f"{ad_}: k5 iki düzeyli GA yeniden üretilemedi {IKI[ad_]['ort']['ga95_puan']} vs {ref}"
        assert IKI[ad_]["ort"]["p_boot"] == K5["EK_iki_duzey_bootstrap"][ad_]["p_boot"]
    IKI_B = iki_duzey(SEED_BRIEF)
    # nokta tahminleri + örnek-bootstrap (plan) GA'sı + seed-eşli t (set başı)
    ORNEK_GA = {"P1": "P1", "P2": "P2", "P3b": "P3b", "E_v1kal_tam": "E_v1kal_tam", "E_4sablon_ort_kal": "E_4sablon_ort_kal"}

    def nokta(a_, b_, u):
        def m5(x):
            if x in ("SF", "H03", "H01", "A1"):
                return float(np.mean([VEC[(x, k)][u].mean() for k in range(5)]))
            return float(VEC[x][u].mean())
        return 100 * (m5(a_) - m5(b_))

    def seed_vec(x, u):
        return [float(VEC[(x, k)][u].mean()) for k in range(5)]
    Ares = {"yontem": "k5_analiz.py §EK iki düzeyli bootstrap'ın aynısı: her birimde (set) örnekler yerine koyarak yeniden örneklenir "
                      "(500'lük bloklar, birim sırası sst2,cr,trec,agnews,ag1000), ardından 5 seed yerine koyarak çekilir (eşli k; "
                      "SF seed k ↔ H01/A1 alt küme k); rng default_rng(20261020) = k5'in iki düzeyli rng'si (ort GA'ları k5 ile "
                      "birebir). Holm uygulanmaz; ham p_boot raporlanır.", "rng": SEED_K5_IKI, "rng_duyarlilik": SEED_BRIEF,
            "karsilastirma": {}}
    for ad_, (a_, b_, bs_) in TANIM.items():
        r = {"aciklama": {"P1": "SF-8 − LLM v1 ham", "P2": "SF-8 − H01 kalibre (U400_k)", "P3b": "H03 − SF-8",
                          "E_v1kal_tam": "SF-8 − LLM v1 kalibre U0[:100]", "E_4sablon_ort_kal": "SF-8 − v1–v4 kalibre ort. (alt1000 ölçeği)",
                          "SF_eksi_A1": "SF-8 − LLM v1 A1 aritmetik önsel (U400_k)", "SF_eksi_A2": "SF-8 − LLM v1 A2 içerik-serbest önsel"}[ad_],
             "ort": {"delta_puan": float(np.mean([nokta(a_, b_, u) for u in bs_])), **IKI[ad_]["ort"],
                     "ga95_puan_rng20261019": IKI_B[ad_]["ort"]["ga95_puan"]}, "set": {}}
        if ad_ in ORNEK_GA:
            r["ort"]["ornek_bootstrap_ga95_puan"] = K5["karsilastirmalar"][ORNEK_GA[ad_]]["ga95_puan"]
        for u in bs_:
            s = {"delta_puan": nokta(a_, b_, u), **IKI[ad_]["set"][u], "ga95_puan_rng20261019": IKI_B[ad_]["set"][u]["ga95_puan"],
                 "n": int(len(gold[u]))}
            if ad_ in ORNEK_GA:
                s["ornek_bootstrap_ga95_puan"] = K5["karsilastirmalar"][ORNEK_GA[ad_]]["set"][u]["ga95_puan"]
                assert abs(s["delta_puan"] - K5["karsilastirmalar"][ORNEK_GA[ad_]]["set"][u]["delta_puan"]) < 1e-9
            if isinstance(a_, str) and isinstance(b_, str) and a_ in ("SF", "H03", "H01", "A1") and b_ in ("SF", "H03", "H01", "A1"):
                s["seed_esli_t_p"] = float(stats.ttest_rel(seed_vec(a_, u), seed_vec(b_, u)).pvalue)
                s["a_seed"] = seed_vec(a_, u); s["b_seed"] = seed_vec(b_, u)
            s["iki_duzey_ga_sifiri_dislar"] = bool(s["ga95_puan"][0] > 0 or s["ga95_puan"][1] < 0)
            r["set"][u] = s
        Ares["karsilastirma"][ad_] = r
    Ares["duyarlilik_max_ga_farki_puan"] = max(
        abs(x - y) for ad_ in TANIM for u in list(IKI[ad_]["set"]) for x, y in
        zip(IKI[ad_]["set"][u]["ga95_puan"], IKI_B[ad_]["set"][u]["ga95_puan"]))
    OUT["A_iki_duzey_set"] = Ares

    # ================================================================ C. TREC mekanizması
    S1 = {row["satir"]: row for row in K5["S1"]}
    C = {}
    # (i) kalibrasyon kazancı val vs test (kal − ham), puan
    kaz = {}
    satirlar = {"v1": ("LLM v1 ham (tam)", "LLM v1 kal (tam)")}
    for v in ["v2", "v3", "v4", "v5"]:
        satirlar[v] = (f"LLM {v} ham (alt1000)" + (" [oracle-şablon]" if v == "v5" else ""),
                       f"LLM {v} kal (alt1000)" + (" [oracle-şablon]" if v == "v5" else ""))
    satirlar["H01"] = ("LLM v1 ham (tam)", "H01 kalibre U400 (5 alt küme)")
    for v, (h, kk) in satirlar.items():
        kaz[v] = {}
        for u in list(S1[kk]["set"].keys()) + ["ort"]:
            hv = S1[h]["set"][u] if u != "ort" else S1[h]["ort"]
            if u not in S1[h]["set"] and u != "ort":   # H01 tam ↔ v1 ham tam
                hv = S1[h]["set"]["agnews"]
            kv = S1[kk]["set"][u] if u != "ort" else S1[kk]["ort"]
            kaz[v][u] = {"val_puan": 100 * (kv["val"] - hv["val"]), "test_puan": 100 * (kv["test"] - hv["test"])}
            kaz[v][u]["test_eksi_val_puan"] = kaz[v][u]["test_puan"] - kaz[v][u]["val_puan"]
    C["i_kalibrasyon_kazanci"] = {"not": "kazanç = kalibre − ham (puan); S1 değerlerinden (val bant değerleri 4 haneye yuvarlı, ≤0.01 puan); v2–v5 test AG alt1000, val AG tam 500; H01 hamı = v1 ham",
                                  "kol": kaz}
    # (ii) seed std val vs test (puan), SF-8 / H03 / H01
    SFV = val_kosum("baseline_setfit", "k3-baseline-v2"); H03V = val_kosum("H03_sifir_etiket_pl8", "tur1")
    assert len(SFV) == 5 and len(H03V) == 5
    stdtab = {}
    for ad_, V_, key, T_ in (("SF-8", SFV, "val_acc_{}", SF), ("H03", H03V, "h03_val_acc_{}", H03), ("H01", H01VAL, "h01_val_acc_{}", H01)):
        stdtab[ad_] = {}
        for u in TAM:
            vv = [100 * m_[key.format(u)] for _, _, m_ in V_]
            tt = [100 * float(T_[k][u].mean()) for k in range(5)]
            stdtab[ad_][u] = {"val_seed": vv, "test_seed": tt, "val_std": stdev(vv), "test_std": stdev(tt),
                              "oran_test_val": stdev(tt) / stdev(vv) if stdev(vv) > 0 else None}
    C["ii_seed_std"] = stdtab
    # (iii) SF-8 TREC sınıf recall'u seed başına (val ve test) + DESC karışıklığı
    ad = k6.TREC_KISA
    gt = gold["trec"]; gv_trec = val_gold("trec")
    rec = {"sinif": ad, "test": {}, "val": {}, "desc_tahmin_dagilimi_test": {}, "desc_tahmin_dagilimi_val": {}}
    for k in range(5):
        Rt = k6.preds(G[("baseline_setfit-test", k)], "trec"); pt = np.array([r["pred"] for r in Rt])
        Rv = k6.jl(SFV[k][1] / "preds_trec.jsonl"); pv = np.array([r["pred"] for r in Rv]); gvv = np.array([r["gold"] for r in Rv])
        assert np.array_equal(gvv, gv_trec), "SF val preds sırası val.jsonl ile aynı değil"
        assert abs((pv == gvv).mean() - SFV[k][2]["val_acc_trec"]) < 1e-12
        rec["test"][f"s{k}"] = [float((pt[gt == c] == c).mean()) for c in range(6)]
        rec["val"][f"s{k}"] = [float((pv[gvv == c] == c).mean()) for c in range(6)]
        rec["desc_tahmin_dagilimi_test"][f"s{k}"] = [int(((pt == j) & (gt == 0)).sum()) for j in range(6)]
        rec["desc_tahmin_dagilimi_val"][f"s{k}"] = [int(((pv == j) & (gvv == 0)).sum()) for j in range(6)]
    for sp in ("test", "val"):
        M = np.array([rec[sp][f"s{k}"] for k in range(5)])
        rec[f"{sp}_sinif_std_puan"] = (100 * M.std(0, ddof=1)).tolist()
        rec[f"{sp}_sinif_ort"] = M.mean(0).tolist()
        rec[f"{sp}_sinif_min"] = M.min(0).tolist(); rec[f"{sp}_sinif_max"] = M.max(0).tolist()
    rec["n_test_sinif"] = [int((gt == c).sum()) for c in range(6)]; rec["n_val_sinif"] = [int((gv_trec == c).sum()) for c in range(6)]
    # tek-seed TREC test acc'nin hangi sınıftan düştüğü: seed acc − 5 seed ort. acc'nin sınıf katkıları
    acc_t = np.array([float(SF[k]["trec"].mean()) for k in range(5)])
    Mt = np.array([rec["test"][f"s{k}"] for k in range(5)]); pt_oran = np.array(rec["n_test_sinif"]) / len(gt)
    rec["seed_acc_sapma_sinif_katkisi_puan"] = {f"s{k}": (100 * (Mt[k] - Mt.mean(0)) * pt_oran).tolist() for k in range(5)}
    rec["seed_test_acc"] = acc_t.tolist()
    C["iii_sf_trec_sinif_recall"] = rec
    # (iv) sınıf karışımı ↔ sınıf-içi ayrıştırması (EK_trec_karisim + S1 val)
    TK = K5["EK_trec_karisim"]
    # val TREC doğrulukları TAM hassasiyetle (S1'deki bant değerleri 4 haneye yuvarlı): koşum metrics'i + önbellek
    val_trec = {"SF-8": mean(m_["val_acc_trec"] for _, _, m_ in SFV), "H03": mean(m_["h03_val_acc_trec"] for _, _, m_ in H03V),
                "H01": mean(m_["h01_val_acc_trec"] for _, _, m_ in H01VAL)}
    gvt_all = val_gold("trec")
    for v in ["v1", "v2", "v3", "v4", "v5"]:
        dz = "llm0" if v == "v1" else f"llm0_p{v[1]}"
        Svv, ivv = onb(dz, "trec", "val"); gg = gvt_all[ivv]
        if v == "v1":
            Suu, iuu = onb("llm0", "trec", "u2000"); upp = {u: j for j, u in enumerate(iuu)}
            bb = Suu[[upp[int(u)] for u in oo.u_permutasyon()[:100]]].mean(0)
        else:
            Suu, _ = onb(dz, "trec", "u100"); bb = Suu.mean(0)
        ah, ak = float((Svv.argmax(1) == gg).mean()), float(((Svv - bb).argmax(1) == gg).mean())
        for x, ref in ((ah, S1[satirlar[v][0]]["set"]["trec"]["val"]), (ak, S1[satirlar[v][1]]["set"]["trec"]["val"])):
            assert abs(x - ref) < 6e-5, (v, x, ref)   # S1 bant değeri 4 haneye yuvarlı
        if v != "v1":
            mh = val_kosum(f"H05_prompt_{v}", "tur2-v2"); assert len(mh) == 1
            assert abs(ah - mh[0][2]["val_acc_trec"]) < 1e-12 and abs(ak - mh[0][2]["kal_val_acc_trec"]) < 1e-12, (v, ah, ak)
        val_trec[f"{v}_ham"], val_trec[f"{v}_kal"] = ah, ak
    ayr = {}
    sfv, sft, sfm = val_trec["SF-8"], TK["satir"]["SF-8"]["test_acc"], TK["satir"]["SF-8"]["val_karisimiyla_test_acc"]
    for kol_, r in TK["satir"].items():
        av, at, am = val_trec[kol_], r["test_acc"], r["val_karisimiyla_test_acc"]
        ayr[kol_] = {"val_acc": av, "test_acc": at, "test_val_karisimi_acc": am,
                     "kol_kayma_puan": 100 * (at - av), "kol_karisim_bileseni_puan": 100 * (at - am),
                     "kol_sinif_ici_bileseni_puan": 100 * (am - av),
                     "fark_SF_eksi_kol_val_puan": 100 * (sfv - av), "fark_SF_eksi_kol_test_puan": 100 * (sft - at),
                     "fark_SF_eksi_kol_test_valkarisim_puan": 100 * (sfm - am)}
        f = ayr[kol_]
        f["fark_degisim_toplam_puan"] = f["fark_SF_eksi_kol_test_puan"] - f["fark_SF_eksi_kol_val_puan"]
        f["fark_degisim_karisim_puan"] = f["fark_SF_eksi_kol_test_puan"] - f["fark_SF_eksi_kol_test_valkarisim_puan"]
        f["fark_degisim_sinif_ici_puan"] = f["fark_SF_eksi_kol_test_valkarisim_puan"] - f["fark_SF_eksi_kol_val_puan"]
    C["iv_karisim_ayristirma"] = {"tv_val_test": TK["tv_val_test"], "sinif_orani_val": TK["sinif_orani_val"],
                                  "sinif_orani_test": TK["sinif_orani_test"],
                                  "tanim": "kol kayması (test − val) = karışım bileşeni (test − test@val-karışımı) + sınıf-içi bileşeni "
                                           "(test@val-karışımı − val). test@val-karışımı = Σ_c recall_test(c)·p_val(c).",
                                  "kol": ayr}
    # sınıf başı recall val vs test (SF-8 5-seed ort., v1 ham, v1 kal U100, H01 5 alt küme ort.)
    srec = {}
    # val tahminleri
    Sv, iv = onb("llm0", "trec", "val"); gvt = gv_trec[iv]
    Su, iu = onb("llm0", "trec", "u2000"); upos = {u: j for j, u in enumerate(iu)}
    b100 = Su[[upos[u] for u in [int(i) for i in oo.u_permutasyon()[:100]]]].mean(0)
    pv_ham = Sv.argmax(1); pv_kal = (Sv - b100).argmax(1)
    assert abs((pv_kal == gvt).mean() - S1["LLM v1 kal (tam)"]["set"]["trec"]["val"]) < 1e-12, "v1 kal val yeniden üretilemedi"
    assert abs((pv_ham == gvt).mean() - S1["LLM v1 ham (tam)"]["set"]["trec"]["val"]) < 1e-12
    m_v1t = k6.jread(LLM["v1"]["d"] / "metrics.json")
    b_m = np.array([m_v1t[f"kal_onsel_trec_{c}"] for c in range(6)])
    assert np.allclose(b_m, b100, atol=1e-12), "v1 test kal önseli U0[:100] değil"
    def rvec(p, g):
        return [float((p[g == c] == c).mean()) for c in range(6)]
    R_t_v1 = k6.preds(LLM["v1"]["d"], "trec")
    srec["v1_ham"] = {"val": rvec(pv_ham, gvt), "test": rvec(np.array([r["pred"] for r in R_t_v1]), gt)}
    srec["v1_kal"] = {"val": rvec(pv_kal, gvt), "test": rvec(np.array([r["pred_kal"] for r in R_t_v1]), gt)}
    h01v = []
    for k in range(5):
        Rv = k6.jl(H01VAL[k][1] / "preds_trec.jsonl")
        pv = np.array([r["pred"] for r in Rv]); g_ = np.array([r["gold"] for r in Rv])
        h01v.append(rvec(pv, g_))
    srec["H01"] = {"val": np.mean(h01v, 0).tolist(), "test": np.mean([rvec(PRED_H01[(k, "trec")], gt) for k in range(5)], 0).tolist()}
    srec["SF-8"] = {"val": rec["val_sinif_ort"], "test": rec["test_sinif_ort"]}
    for kk in srec:
        srec[kk]["test_eksi_val_puan"] = [100 * (a - b) for a, b in zip(srec[kk]["test"], srec[kk]["val"])]
    C["iv_sinif_recall_val_test"] = {"sinif": ad, "kol": srec}
    # (v) ham LLM TREC sınıf yığılması val vs test (v1–v5)
    yig = {}
    pg_v = np.bincount(gvt, minlength=6) / len(gvt); pg_t = np.bincount(gt, minlength=6) / len(gt)
    for v in ["v1", "v2", "v3", "v4", "v5"]:
        dz = "llm0" if v == "v1" else f"llm0_p{v[1]}"
        Svv, ivv = onb(dz, "trec", "val"); gg = gv_trec[ivv]
        pvv = Svv.argmax(1)
        ref_val = S1[satirlar[v][0]]["set"]["trec"]["val"]
        assert abs((pvv == gg).mean() - ref_val) < 6e-5, f"{v} ham val TREC yeniden üretilemedi"
        ptt = np.array([r["pred"] for r in k6.preds(LLM[v]["d"], "trec")])
        qv = np.bincount(pvv, minlength=6) / len(pvv); qt = np.bincount(ptt, minlength=6) / len(ptt)
        yig[v] = {"pred_oran_val": qv.tolist(), "pred_oran_test": qt.tolist(), "cogunluk_val": float(qv.max()),
                  "cogunluk_sinif_val": ad[int(qv.argmax())], "cogunluk_test": float(qt.max()), "cogunluk_sinif_test": ad[int(qt.argmax())],
                  "tv_pred_gold_val": float(0.5 * np.abs(qv - pg_v).sum()), "tv_pred_gold_test": float(0.5 * np.abs(qt - pg_t).sum()),
                  "acc_val": float((pvv == gg).mean()), "acc_test": float((ptt == gt).mean())}
    C["v_ham_yigilma"] = {"sinif": ad, "gold_oran_val": pg_v.tolist(), "gold_oran_test": pg_t.tolist(), "sablon": yig}
    OUT["C_trec_mekanizma"] = C
    OUT["D_negatif_kontrol"] = neg

    # ================================================================ F. doğrulama bloğu: örnek bootstrap GA (SF-8 − kol), test kuralının aynısı
    def val_vec_runs(V_, ):
        out = {}
        for st in SETLER:
            arrs = []
            for _, d, _m in V_:
                R = k6.jl(d / f"preds_{st}.jsonl"); g = np.array([r["gold"] for r in R])
                assert np.array_equal(g, val_gold(st)), f"val preds sırası {d.name} {st}"
                arrs.append((np.array([r["pred"] for r in R]) == g).astype(float))
            out[st] = np.mean(arrs, axis=0)
        return out
    VV = {"SF": val_vec_runs(SFV), "H03": val_vec_runs(H03V)}
    h01_arr = {}
    for st in SETLER:
        arrs = []
        for _, d, _m in H01VAL:
            R = k6.jl(d / f"preds_{st}.jsonl"); R.sort(key=lambda r: r["val_index"])
            g = np.array([r["gold"] for r in R]); assert np.array_equal(g, val_gold(st))
            arrs.append((np.array([r["pred"] for r in R]) == g).astype(float))
        h01_arr[st] = np.mean(arrs, axis=0)
    VV["H01"] = h01_arr
    v1h, v1k = {}, {}
    for st in SETLER:
        Sv_, iv_ = onb("llm0", st, "val"); Su_, iu_ = onb("llm0", st, "u2000"); up = {u: j for j, u in enumerate(iu_)}
        g = val_gold(st)
        assert iv_ == list(range(len(g))), f"{st}: val önbellek sırası"
        b = Su_[[up[u] for u in [int(i) for i in oo.u_permutasyon()[:100]]]].mean(0)
        v1h[st] = (Sv_.argmax(1) == g).astype(float); v1k[st] = ((Sv_ - b).argmax(1) == g).astype(float)
        assert abs(v1k[st].mean() - S1["LLM v1 kal (tam)"]["set"][st]["val"]) < 6e-5
    VV["V1HAM"], VV["V1KAL"] = v1h, v1k
    rng = np.random.default_rng(SEED_BRIEF)
    VGA = {"yontem": "set içi örnek yeniden örnekleme (B=10000, default_rng(20261019), 500'lük bloklar), SF-8 ve H03/H01 tarafında "
                     "örnek başı 5-seed/5-alt küme ortalama doğruluğu (test planının yöntemi); Δ = SF-8 − kol; ort = set Δ'larının makro "
                     "ortalaması. Seed varyansı yok; Holm yok; plan dışı betimsel.", "kol": {}}
    BOOT = {}
    for st in SETLER:
        n = len(VV["SF"][st]); out = {kk: np.empty(B) for kk in ("H03", "H01", "V1HAM", "V1KAL")}
        for c0 in range(0, B, CH):
            idx = rng.integers(0, n, size=(min(CH, B - c0), n))
            for kk in out:
                out[kk][c0:c0 + idx.shape[0]] = (VV["SF"][st] - VV[kk][st])[idx].mean(1)
        BOOT[st] = out
    for kk in ("H03", "H01", "V1HAM", "V1KAL"):
        r = {"set": {}}
        for st in SETLER:
            dlt = 100 * float((VV["SF"][st] - VV[kk][st]).mean())
            r["set"][st] = {"delta_puan": dlt, "ga95_puan": ga(BOOT[st][kk]), "p_boot": p_boot(BOOT[st][kk])}
        dist = np.mean([BOOT[st][kk] for st in SETLER], axis=0)
        r["ort"] = {"delta_puan": float(np.mean([r["set"][st]["delta_puan"] for st in SETLER])), "ga95_puan": ga(dist), "p_boot": p_boot(dist)}
        for st in SETLER + ["ort"]:
            x = r["set"][st] if st != "ort" else r["ort"]
            x["ga_sifiri_dislar"] = bool(x["ga95_puan"][0] > 0 or x["ga95_puan"][1] < 0)
        VGA["kol"][kk] = r
    # val doğrulukları kayıtlı metriklerle aynı mı
    for st in SETLER:
        kontrol.append(("val SF ort", st, -1, abs(VV["SF"][st].mean() - mean(m_[f"val_acc_{st}"] for _, _, m_ in SFV))))
        kontrol.append(("val H01 ort", st, -1, abs(VV["H01"][st].mean() - mean(m_[f"h01_val_acc_{st}"] for _, _, m_ in H01VAL))))
        kontrol.append(("val H03 ort", st, -1, abs(VV["H03"][st].mean() - mean(m_[f"h03_val_acc_{st}"] for _, _, m_ in H03V))))
    assert max(f for *_, f in kontrol) < 1e-9, max(kontrol, key=lambda x: x[-1])
    OUT["F_val_ornek_bootstrap"] = VGA

    # ================================================================ E. kanıt boşluğu
    OUT["E_kanit_boslugu"] = {"tutarlilik_n_kontrol": K5["tutarlilik"]["n_kontrol"],
                              "tutarlilik_max_fark": K5["tutarlilik"]["metrics_preds_max_fark"],
                              "kaynak": "sonuclar/k5-test-sonuc.json → tutarlilik.n_kontrol (k5_analiz.py:135-138, acc_kontrol çağrı sayısı)"}
    OUT["_kontroller"] = {"n": len(kontrol), "max_fark": max(f for *_, f in kontrol)}
    OUT["_uretim"]["sure_sn"] = round(time.time() - t0, 1)
    (SON / "revizyon1-analiz.json").write_text(json.dumps(OUT, ensure_ascii=False, indent=1), encoding="utf-8")
    md_yaz(OUT)
    print(f"tamam: {OUT['_uretim']['sure_sn']} s; {len(kontrol)} yeniden-üretim kontrolü, max fark {OUT['_kontroller']['max_fark']:.1e}")


def f(x, d=2):
    return f"{x:+.{d}f}"


def gas(g):
    return f"[{g[0]:+.2f}, {g[1]:+.2f}]"


def md_yaz(O):
    L = ["# Revizyon 1 analizleri (hakem tur 1) — PLAN DIŞI, BETİMSEL", "",
         f"*Üretim: `varyantlar/K6_makale/revizyon1_analiz.py` · {O['_uretim']['tarih']} · {O['_uretim']['sure_sn']} s CPU. "
         "Makale için sonradan eklendi; test kilidi açıldıktan sonra; seçim/ayar yok; ön-kayıtlı hükümler değişmez. "
         f"Yeniden-üretim kontrolleri: {O['_kontroller']['n']}, max |fark| = {O['_kontroller']['max_fark']:.1e}. Puan = yüzde puanı.*", ""]
    A = O["A_iki_duzey_set"]
    L += ["## A. Set düzeyi iki düzeyli bootstrap (seed + örnek)", "", A["yontem"], "",
          "| karşılaştırma | birim | Δ | örnek-bootstrap GA (plan) | iki düzeyli GA | iki düzeyli p | seed-eşli t p | GA (rng 20261019) |",
          "|---|---|---|---|---|---|---|---|"]
    for ad_, r in A["karsilastirma"].items():
        for u, s in list(r["set"].items()) + [("ort", r["ort"])]:
            L.append(f"| {ad_} | {u} | {f(s['delta_puan'])} | {gas(s['ornek_bootstrap_ga95_puan']) if 'ornek_bootstrap_ga95_puan' in s else '—'} | "
                     f"{gas(s['ga95_puan'])} | {s['p_boot']:.4f} | {('%.3f' % s['seed_esli_t_p']) if 'seed_esli_t_p' in s else '—'} | "
                     f"{gas(s['ga95_puan_rng20261019'])} |")
    L += ["", f"rng duyarlılığı: set GA uçlarında en büyük fark {A['duyarlilik_max_ga_farki_puan']:.2f} puan.", ""]
    Bq = O["B_A1_A2_test"]
    L += ["## B. A1 (aritmetik önsel ≈ BC) ve A2 (içerik-serbest) testte", "", Bq["tanim"], "", Bq["yeniden_uretim"], "",
          "| birim | H01 test | A1 test (5 alt küme ort ± std) | A1 − H01 test | A1 − H01 val | A2 test | A2 − H01 test | A2 − H01 val |",
          "|---|---|---|---|---|---|---|---|"]
    for u, s in Bq["set"].items():
        L.append(f"| {u} | {100*s['H01_test_ort']:.2f} | {100*s['A1_test_ort']:.2f} ± {100*s['A1_test_std']:.2f} | {f(s['A1_eksi_H01_test_puan'])} | "
                 f"{f(s['A1_eksi_H01_val_puan'])} | {100*s['A2_test']:.2f} | {f(s['A2_eksi_H01_test_puan'])} | {f(s['A2_eksi_H01_val_puan'])} |")
    C = O["C_trec_mekanizma"]
    L += ["", "## C. TREC val→test mekanizması", "", "### (i) Kalibrasyon kazancı (kalibre − ham), val vs test", "",
          "| kol | SST-2 val/test | CR val/test | TREC val/test | AG val/test | ort val/test |", "|---|---|---|---|---|---|"]
    for v, d in C["i_kalibrasyon_kazanci"]["kol"].items():
        cells = []
        for u in ["sst2", "cr", "trec", "agnews" if "agnews" in d else "ag1000", "ort"]:
            cells.append(f"{f(d[u]['val_puan'])} / {f(d[u]['test_puan'])}")
        L.append(f"| {v} | " + " | ".join(cells) + " |")
    L += ["", "### (ii) Seed/alt küme std'si (puan), val vs test", "", "| kol | SST-2 | CR | TREC | AG |", "|---|---|---|---|---|"]
    for k_, d in C["ii_seed_std"].items():
        L.append(f"| {k_} | " + " | ".join(f"{d[u]['val_std']:.2f} / {d[u]['test_std']:.2f}" for u in TAM) + " |")
    r = C["iii_sf_trec_sinif_recall"]
    L += ["", "### (iii) SF-8 TREC sınıf recall'u seed başına (val / test)", "",
          "| seed | " + " | ".join(r["sinif"]) + " | test acc |", "|---" * 8 + "|"]
    for k in range(5):
        L.append(f"| s{k} | " + " | ".join(f"{a:.2f} / {b:.2f}" for a, b in zip(r["val"][f"s{k}"], r["test"][f"s{k}"])) +
                 f" | {100*r['seed_test_acc'][k]:.1f} |")
    L.append("| std (puan) | " + " | ".join(f"{a:.1f} / {b:.1f}" for a, b in zip(r["val_sinif_std_puan"], r["test_sinif_std_puan"])) + " | |")
    L += ["", f"n sınıf val {r['n_val_sinif']}, test {r['n_test_sinif']}.", "",
          "DESC (gold) test örneklerinin SF tahmin dağılımı (sınıf sırası " + ", ".join(r["sinif"]) + "): " +
          "; ".join(f"s{k} {r['desc_tahmin_dagilimi_test'][f's{k}']}" for k in range(5)), "",
          "Seed acc sapmasının sınıf katkısı (puan, seed − 5 seed ort.): " +
          "; ".join(f"s{k} " + ", ".join(f"{x:+.1f}" for x in r["seed_acc_sapma_sinif_katkisi_puan"][f"s{k}"]) for k in range(5)), ""]
    iv = C["iv_karisim_ayristirma"]
    L += ["### (iv) Sınıf karışımı ↔ sınıf-içi ayrıştırması", "", iv["tanim"], f"TV(val, test) = {iv['tv_val_test']:.3f}.", "",
          "| kol | val | test | test@val-karışımı | kayma | karışım | sınıf-içi | SF−kol val | SF−kol test | Δfark toplam | karışım | sınıf-içi |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for k_, d in iv["kol"].items():
        L.append(f"| {k_} | {100*d['val_acc']:.1f} | {100*d['test_acc']:.1f} | {100*d['test_val_karisimi_acc']:.1f} | {f(d['kol_kayma_puan'],1)} | "
                 f"{f(d['kol_karisim_bileseni_puan'],1)} | {f(d['kol_sinif_ici_bileseni_puan'],1)} | {f(d['fark_SF_eksi_kol_val_puan'],1)} | "
                 f"{f(d['fark_SF_eksi_kol_test_puan'],1)} | {f(d['fark_degisim_toplam_puan'],1)} | {f(d['fark_degisim_karisim_puan'],1)} | "
                 f"{f(d['fark_degisim_sinif_ici_puan'],1)} |")
    sr = C["iv_sinif_recall_val_test"]
    L += ["", "Sınıf başı recall, test − val (puan; " + ", ".join(sr["sinif"]) + "):"]
    for k_, d in sr["kol"].items():
        L.append(f"- {k_}: " + ", ".join(f"{x:+.1f}" for x in d["test_eksi_val_puan"]))
    y = C["v_ham_yigilma"]
    L += ["", "### (v) Ham LLM TREC tahmin dağılımı val vs test", "",
          "gold oran val " + ", ".join(f"{x:.3f}" for x in y["gold_oran_val"]) + " · test " + ", ".join(f"{x:.3f}" for x in y["gold_oran_test"]), "",
          "| şablon | çoğunluk val (sınıf) | çoğunluk test (sınıf) | TV(pred, gold) val | TV test | acc val | acc test |", "|---|---|---|---|---|---|---|"]
    for v, d in y["sablon"].items():
        L.append(f"| {v} | {d['cogunluk_val']:.3f} ({d['cogunluk_sinif_val']}) | {d['cogunluk_test']:.3f} ({d['cogunluk_sinif_test']}) | "
                 f"{d['tv_pred_gold_val']:.3f} | {d['tv_pred_gold_test']:.3f} | {100*d['acc_val']:.1f} | {100*d['acc_test']:.1f} |")
    n = O["D_negatif_kontrol"]
    L += ["", "## D. H01 negatif kontrol tanımı", "", f"- Önsel kaynağı: {n['onsel_kaynagi']}; N = {n['N_onsel']}.", f"- {n['aciklama']}.",
          f"- Val: Δ_neg = {f(n['val']['delta_neg_puan'])} (5 koşum değeri özdeş, std {n['val']['kosum_std']:.1f}; etkin n = 1); "
          f"alan-içi U400_k Δ = {f(n['val']['h01_alan_ici_U400_delta_puan_ort'])} ± {n['val']['h01_alan_ici_U400_delta_puan_std']:.2f} (n=5); "
          f"alan payı (U400) = {f(n['val']['alan_payi_puan_U400'])}; eşleşik boy (AG U, aynı N) Δ = {f(n['val']['alan_ici_esles_N_delta_puan'])}, "
          f"alan payı = {f(n['val']['alan_payi_puan_esles_N'])}.",
          f"- Test (betimsel): Δ_neg = {f(n['test']['delta_neg_puan'])}; alan-içi U400 Δ = {f(n['test']['h01_alan_ici_U400_delta_puan_ort'])}; "
          f"alan payı (U400) = {f(n['test']['alan_payi_puan_U400'])}; eşleşik boy alan payı = {f(n['test']['alan_payi_puan_esles_N'])}.", ""]
    V = O["F_val_ornek_bootstrap"]
    L += ["## F. Doğrulama bloğu için örnek-bootstrap GA (SF-8 − kol)", "", V["yontem"], "",
          "| kol | SST-2 | CR | TREC | AG | ort |", "|---|---|---|---|---|---|"]
    for kk, r in V["kol"].items():
        L.append(f"| {kk} | " + " | ".join(f"{f(r['set'][u]['delta_puan'])} {gas(r['set'][u]['ga95_puan'])}" for u in SETLER) +
                 f" | {f(r['ort']['delta_puan'])} {gas(r['ort']['ga95_puan'])} |")
    E = O["E_kanit_boslugu"]
    L += ["", "## E. Kanıt boşluğu", "", f"preds ↔ metrics yeniden hesap: {E['tutarlilik_n_kontrol']} kontrol, max |fark| = {E['tutarlilik_max_fark']}; kaynak {E['kaynak']}.", ""]
    (SON / "revizyon1-analiz.md").write_text("\n".join(L), encoding="utf-8")


if __name__ == "__main__":
    main()
