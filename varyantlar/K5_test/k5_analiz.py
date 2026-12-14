# -*- coding: utf-8 -*-
"""k5_analiz.py — K5 test planının (sonuclar/k5-test-plani.md §5) AYNEN uygulanması. Yalnız diskteki
runs/*/preds_test_*.jsonl + metrics.json + varyantlar/K5_test/beklenti_bantlari.json üzerinden CPU-ucuz hesap;
model çağrısı yok, yeni koşum yok, ayar/seçim yok.

Birincil: P1, P2, P3a, P3b, P4 — örnek-yeniden-örnekleme bootstrap B=10000, seed 20261019, set içinde tabakalı,
Δ_ort = set Δ'larının makro ortalaması, yüzdelik %95 GA. McNemar seed başı (4 set birleşik 2×2; uyumsuz < 25 kesin
binom, değilse süreklilik düzeltmeli χ²). Holm α=0.05 iki yönlü. "Anlamlı" = GA 0'ı dışlar VE Holm-p < 0.05.
İkincil: S1 val→test, S2 H01 alt küme std, S3 TREC açığı, S4 seçimsiz şablon topluluğu (0 CPU), S5 literatür çıpası.
Ek: sonuclar/ablasyon.csv (val koşumları + test kalibrasyon ablasyonu; yeni koşum yok).

Kullanım: $PY varyantlar/K5_test/k5_analiz.py   (çıktı: sonuclar/k5-test-sonuc.json, k5-test-sonuc.md, ablasyon.csv)
"""
import csv
import hashlib
import json
import math
import sys
import time
from pathlib import Path
from statistics import mean, median, pstdev, stdev

import numpy as np
from scipy import stats

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = Path(__file__).resolve().parent
WS = HERE.parents[1]
RUNS = WS / "runs"
SON = WS / "sonuclar"
DATA = WS / "data"
SETLER = ["sst2", "cr", "trec", "agnews"]
B = 10000
SEED = 20261019
GECERLI_KUYRUK = {"k5-test-v2", "k5-test-v3", "k5-test-v4", "k5-test-v5"}
SABLONLAR = ["v1", "v2", "v3", "v4", "v5"]
ORACLE = "v5"
# Literatür çıpası (notlar/literatur-cipa.md §, Tunstall vd. 2022 Tablo 2; Pauli vd. 2023 Tablo 2), yüzde
CIPA = {"cr": {"Tunstall2022": (88.5, 1.9), "Pauli2023": (89.6, 1.5)},
        "agnews": {"Tunstall2022": (82.9, 2.8), "Pauli2023": (82.8, 2.4)}}


def jl(p):
    with open(p, encoding="utf-8") as f:
        return [json.loads(x) for x in f if x.strip()]


def jread(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


# ------------------------------------------------------------------ koşum envanteri
def gecerli_test_kosumlari():
    G, dislanan = {}, []
    for d in sorted(RUNS.iterdir()):
        cfg, done = d / "config.json", d / ".done"
        if not cfg.exists() or "-test" not in d.name:
            continue
        c = jread(cfg)
        if not str(c.get("varyant", "")).endswith("-test"):
            continue
        rc = jread(done).get("rc") if done.exists() else None
        if int(c.get("asama", 0)) != 3:
            continue
        if c.get("kuyruk") not in GECERLI_KUYRUK or rc != 0:
            dislanan.append({"run": d.name, "kuyruk": c.get("kuyruk"), "rc": rc})
            continue
        k = (c["varyant"], int(c["seed"]))
        assert k not in G, f"çift geçerli koşum: {k}"
        G[k] = d
    return G, dislanan


def preds(d, st):
    rows = jl(d / f"preds_test_{st}.jsonl")
    rows.sort(key=lambda r: r["test_index"])
    return rows


def alt1000_idx():
    man = jread(HERE / "test_metin_manifest.json")
    p = DATA / "agnews" / "test_alt1000_idx.json"
    assert hashlib.sha256(p.read_bytes()).hexdigest() == man["agnews_alt1000_sha256"]
    return np.array(sorted(int(i) for i in jread(p)["indeksler"]))


# ------------------------------------------------------------------ istatistik
def mcnemar(a, b):
    a = np.asarray(a, bool); b = np.asarray(b, bool)
    n10 = int((a & ~b).sum()); n01 = int((~a & b).sum()); n = n10 + n01
    if n == 0:
        return {"b": n10, "c": n01, "p": 1.0, "yontem": "uyumsuz yok"}
    if n < 25:
        p = float(stats.binomtest(min(n10, n01), n, 0.5).pvalue); y = "kesin binom"
    else:
        x2 = (abs(n10 - n01) - 1) ** 2 / n; p = float(stats.chi2.sf(x2, 1)); y = "χ² (süreklilik)"
    return {"b": n10, "c": n01, "p": p, "yontem": y}


def holm(pler):
    m = len(pler); sira = sorted(range(m), key=lambda i: pler[i]); adj = [0.0] * m; enb = 0.0
    for r, i in enumerate(sira):
        enb = max(enb, min(1.0, (m - r) * pler[i])); adj[i] = enb
    return adj


def p_boot(dist):
    k_le = int((dist <= 0).sum()); k_ge = int((dist >= 0).sum())
    return min(1.0, 2 * min(k_le + 1, k_ge + 1) / (len(dist) + 1))


def main():
    t0 = time.time()
    G, dislanan = gecerli_test_kosumlari()
    V = sorted({k[0] for k in G})
    sayim = {v: sorted(s for (vv, s) in G if vv == v) for v in V}
    beklenen = {"baseline_setfit-test": [0, 1, 2, 3, 4], "H03_sifir_etiket_pl8-test": [0, 1, 2, 3, 4],
                "baseline_llm0-test": [0], "H01_llm_kalib_u400-test": [0, 1, 2, 3, 4],
                "H05_prompt_v2-test": [0], "H05_prompt_v3-test": [0], "H05_prompt_v4-test": [0], "H05_prompt_v5-test": [0]}
    assert sayim == beklenen, f"geçerli koşum kümesi beklenenden farklı: {sayim}"
    ALT = alt1000_idx()
    bant = jread(HERE / "beklenti_bantlari.json")

    # ---------------- doğruluk vektörleri
    gold = {}
    tutarlilik = []

    def gold_kontrol(st, g, ad, tam=True):
        key = st if tam else "ag1000"
        if key not in gold:
            gold[key] = g
        else:
            assert np.array_equal(gold[key], g), f"{ad} {st}: gold uyuşmuyor"

    def acc_kontrol(ad, m, anahtar, deger):
        if anahtar in m:
            fark = abs(m[anahtar] - deger); tutarlilik.append((ad, anahtar, fark))
            assert fark < 1e-9, f"{ad} {anahtar}: metrics {m[anahtar]} ≠ preds {deger}"

    SF, H03, H01, H01ham = {}, {}, {}, {}
    run_ad = {}
    for (v, s), d in G.items():
        run_ad[f"{v}/s{s}"] = d.name
    for k in range(5):
        for v, hedef in (("baseline_setfit-test", SF), ("H03_sifir_etiket_pl8-test", H03), ("H01_llm_kalib_u400-test", H01)):
            d = G[(v, k)]; m = jread(d / "metrics.json"); hedef[k] = {}
            if v.startswith("H01"):
                H01ham[k] = {}
            for st in SETLER:
                R = preds(d, st)
                assert [r["test_index"] for r in R] == list(range(len(R)))
                g = np.array([r["gold"] for r in R]); gold_kontrol(st, g, v)
                c = np.array([r["pred"] for r in R]) == g
                hedef[k][st] = c
                acc_kontrol(f"{v}/s{k}", m, f"test_acc_{st}", float(c.mean()))
                if v.startswith("H01"):
                    ch = np.array([r["pred_ham"] for r in R]) == g
                    H01ham[k][st] = ch
                    acc_kontrol(f"{v}/s{k}", m, f"test_ham_acc_{st}", float(ch.mean()))
                if st == "agnews":
                    gold_kontrol("agnews", g, v)
    # LLM şablonları: ham/kal + logp (S4 için) ; v1 tam test, v2–v5 SST-2/CR/TREC tam + AG alt1000
    LLM = {}   # LLM[v][tur][birim] -> bool ; birim ∈ sst2,cr,trec,agnews(yalnız v1),ag1000
    LOGK = {}  # LOGK[v][birim] -> kalibre log-skor matrisi (S − b)
    eslesme_kal = {}
    for v in SABLONLAR:
        d = G[("baseline_llm0-test", 0)] if v == "v1" else G[(f"H05_prompt_{v}-test", 0)]
        m = jread(d / "metrics.json")
        LLM[v] = {"ham": {}, "kal": {}}; LOGK[v] = {}
        for st in SETLER:
            R = preds(d, st)
            ti = np.array([r["test_index"] for r in R])
            g = np.array([r["gold"] for r in R])
            S = np.array([r["logp"] for r in R], dtype=float)
            K = S.shape[1]
            b = np.array([m[f"kal_onsel_{st}_{c}"] for c in range(K)])
            ph = np.array([r["pred"] for r in R]); pk = np.array([r["pred_kal"] for r in R])
            eslesme_kal[f"{v}_{st}"] = float(((S - b).argmax(1) == pk).mean())
            if st == "agnews" and v != "v1":
                assert np.array_equal(ti, ALT), f"{v}: AG alt1000 indeksleri uyuşmuyor"
                gold_kontrol("agnews", g, v, tam=False)
                LLM[v]["ham"]["ag1000"] = ph == g; LLM[v]["kal"]["ag1000"] = pk == g; LOGK[v]["ag1000"] = S - b
                acc_kontrol(v, m, "test_acc_agnews_alt1000", float((ph == g).mean()))
                acc_kontrol(v, m, "kal_test_acc_agnews_alt1000", float((pk == g).mean()))
                continue
            assert np.array_equal(ti, np.arange(len(R)))
            gold_kontrol(st, g, v)
            LLM[v]["ham"][st] = ph == g; LLM[v]["kal"][st] = pk == g; LOGK[v][st] = S - b
            acc_kontrol(v, m, f"test_acc_{st}", float((ph == g).mean()))
            acc_kontrol(v, m, f"kal_test_acc_{st}", float((pk == g).mean()))
            if st == "agnews":   # v1: alt1000 tam testten okunur
                LLM[v]["ham"]["ag1000"] = (ph == g)[ALT]; LLM[v]["kal"]["ag1000"] = (pk == g)[ALT]
                LOGK[v]["ag1000"] = (S - b)[ALT]
    gold["ag1000"] = gold.get("ag1000", gold["agnews"][ALT])
    assert np.array_equal(gold["ag1000"], gold["agnews"][ALT]), "alt1000 gold tam testle uyuşmuyor"

    def alt(vec_by_set):  # tam → alt1000 ölçeği
        return {"sst2": vec_by_set["sst2"], "cr": vec_by_set["cr"], "trec": vec_by_set["trec"], "ag1000": vec_by_set["agnews"][ALT]}

    TAM = ["sst2", "cr", "trec", "agnews"]; ALTB = ["sst2", "cr", "trec", "ag1000"]
    ort5 = lambda D: {st: np.mean([D[k][st].astype(float) for k in range(5)], axis=0) for st in D[0]}  # noqa: E731
    SFm, H03m, H01m = ort5(SF), ort5(H03), ort5(H01)
    SFm_alt = alt(SFm)

    # ---------------- S4: seçimsiz şablon topluluğu (kalibre log-skor ortalaması)
    ENS = {}
    for bb in ALTB:
        E = np.mean([LOGK[v][bb] for v in SABLONLAR], axis=0)
        ENS[bb] = E.argmax(1) == gold[bb]

    # ---------------- karşılaştırmalar
    def fl(D):
        return {k: v.astype(float) for k, v in D.items()}
    KARS = {}

    def ekle(ad, olcek, a, b, aciklama, aile):
        birimler = TAM if olcek == "tam" else ALTB
        KARS[ad] = {"olcek": olcek, "birimler": birimler, "d": {u: a[u] - b[u] for u in birimler},
                    "a_acc": {u: float(a[u].mean()) for u in birimler}, "b_acc": {u: float(b[u].mean()) for u in birimler},
                    "aciklama": aciklama, "aile": aile}
    ekle("P1", "tam", SFm, fl(LLM["v1"]["ham"]), "SF-8 − LLM v1 ham", "birincil")
    ekle("P2", "tam", SFm, H01m, "SF-8 − H01 kalibre (U400_k, 5 alt küme ort.)", "birincil")
    ekle("P3a", "tam", H03m, fl(LLM["v1"]["ham"]), "H03 − öğretmen LLM v1 ham", "birincil")
    ekle("P3b", "tam", H03m, SFm, "H03 − SF-8", "birincil")
    for v in SABLONLAR:
        for tur in ("ham", "kal"):
            ekle(f"P4_{v}_{tur}", "alt", SFm_alt, fl(LLM[v][tur]), f"SF-8 − LLM {v} {tur} (alt1000 ölçeği)",
                 "birincil-P4" if v != ORACLE else "oracle-şablon (aile dışı)")
    ekle("S4_ens_kal", "alt", SFm_alt, fl(ENS), "SF-8 − seçimsiz 5-şablon kalibre topluluğu", "ikincil")
    ekle("E_v1kal_tam", "tam", SFm, fl(LLM["v1"]["kal"]), "SF-8 − LLM v1 kalibre U0[:100] (tam)", "betimsel")
    ort_sablon_kal = {u: np.mean([LLM[v]["kal"][u].astype(float) for v in SABLONLAR], axis=0) for u in ALTB}
    ort_sablon_kal14 = {u: np.mean([LLM[v]["kal"][u].astype(float) for v in SABLONLAR if v != ORACLE], axis=0) for u in ALTB}
    ekle("E_5sablon_ort_kal", "alt", SFm_alt, ort_sablon_kal, "SF-8 − 5 şablonun ort. kalibre doğruluğu", "betimsel")
    ekle("E_4sablon_ort_kal", "alt", SFm_alt, ort_sablon_kal14, "SF-8 − v1–v4 ort. kalibre doğruluğu (oracle hariç)", "betimsel")
    ekle("E_ens_vs_v1kal", "alt", fl(ENS), fl(LLM["v1"]["kal"]), "Topluluk − v1 kalibre", "betimsel")
    ekle("E_H01_vs_v1ham", "tam", H01m, fl(LLM["v1"]["ham"]), "H01 kalibre − v1 ham (kalibrasyon etkisi)", "betimsel")
    ekle("E_H03_vs_H01", "tam", H03m, H01m, "H03 − H01 kalibre", "betimsel")

    # ---------------- bootstrap (ortak yeniden örnekler; birim sırası sabit)
    rng = np.random.default_rng(SEED)
    birim_sira = ["sst2", "cr", "trec", "agnews", "ag1000"]
    BOOT = {ad: {} for ad in KARS}
    CH = 500
    for u in birim_sira:
        n = len(gold[u])
        ilgili = [ad for ad in KARS if u in KARS[ad]["birimler"]]
        out = {ad: np.empty(B) for ad in ilgili}
        for c0 in range(0, B, CH):
            idx = rng.integers(0, n, size=(min(CH, B - c0), n))
            for ad in ilgili:
                out[ad][c0:c0 + idx.shape[0]] = KARS[ad]["d"][u][idx].mean(1)
        for ad in ilgili:
            BOOT[ad][u] = out[ad]
    SON_K = {}
    for ad, K_ in KARS.items():
        bs = K_["birimler"]
        dist = np.mean([BOOT[ad][u] for u in bs], axis=0)
        nokta = float(np.mean([K_["d"][u].mean() for u in bs]))
        r = {"aciklama": K_["aciklama"], "aile": K_["aile"], "olcek": K_["olcek"],
             "delta_ort_puan": 100 * nokta, "ga95_puan": [100 * float(np.percentile(dist, 2.5)), 100 * float(np.percentile(dist, 97.5))],
             "p_boot": p_boot(dist), "a_acc_ort": float(np.mean(list(K_["a_acc"].values()))),
             "b_acc_ort": float(np.mean(list(K_["b_acc"].values()))), "set": {}}
        for u in bs:
            du = BOOT[ad][u]
            r["set"][u] = {"delta_puan": 100 * float(K_["d"][u].mean()),
                           "ga95_puan": [100 * float(np.percentile(du, 2.5)), 100 * float(np.percentile(du, 97.5))],
                           "a_acc": K_["a_acc"][u], "b_acc": K_["b_acc"][u], "n": int(len(K_["d"][u]))}
        SON_K[ad] = r

    # ---------------- McNemar seed başı
    def birlesik(D, bs):
        return np.concatenate([D[u] for u in bs])
    MC = {}
    for k in range(5):
        MC.setdefault("P1", []).append(mcnemar(birlesik(SF[k], TAM), birlesik(LLM["v1"]["ham"], TAM)))
        MC.setdefault("P2", []).append(mcnemar(birlesik(SF[k], TAM), birlesik(H01[k], TAM)))
        MC.setdefault("P3a", []).append(mcnemar(birlesik(H03[k], TAM), birlesik(LLM["v1"]["ham"], TAM)))
        MC.setdefault("P3b", []).append(mcnemar(birlesik(H03[k], TAM), birlesik(SF[k], TAM)))
        SFk_alt = alt(SF[k])
        for v in SABLONLAR:
            for tur in ("ham", "kal"):
                MC.setdefault(f"P4_{v}_{tur}", []).append(mcnemar(birlesik(SFk_alt, ALTB), birlesik(LLM[v][tur], ALTB)))
        MC.setdefault("S4_ens_kal", []).append(mcnemar(birlesik(SFk_alt, ALTB), birlesik(ENS, ALTB)))
    for ad, L in MC.items():
        SON_K[ad]["mcnemar"] = L
        SON_K[ad]["mcnemar_n"] = int(sum(len(gold[u]) for u in KARS[ad]["birimler"]))
        SON_K[ad]["mcnemar_anlamli_seed"] = int(sum(1 for x in L if x["p"] < 0.05))
        SON_K[ad]["mcnemar_p_max"] = max(x["p"] for x in L)

    # ---------------- Holm (birincil aile: P1, P2, P3a, P3b, P4 v1–v4 ham+kal)
    aile = ["P1", "P2", "P3a", "P3b"] + [f"P4_{v}_{t}" for v in SABLONLAR if v != ORACLE for t in ("ham", "kal")]
    adj = holm([SON_K[a]["p_boot"] for a in aile])
    adj_mc = holm([SON_K[a]["mcnemar_p_max"] for a in aile])
    for a, p, pm in zip(aile, adj, adj_mc):
        r = SON_K[a]; r["holm_p"] = p; r["holm_p_mcnemar_max"] = pm
        lo, hi = r["ga95_puan"]
        r["anlamli"] = bool((lo > 0 or hi < 0) and p < 0.05)
    # oracle: aileye eklenseydi (duyarlılık)
    aile_o = aile + [f"P4_{ORACLE}_ham", f"P4_{ORACLE}_kal"]
    adj_o = holm([SON_K[a]["p_boot"] for a in aile_o])
    for a, p in zip(aile_o, adj_o):
        SON_K[a]["holm_p_oracle_dahil"] = p
    for a in (f"P4_{ORACLE}_ham", f"P4_{ORACLE}_kal"):
        lo, hi = SON_K[a]["ga95_puan"]
        SON_K[a]["anlamli_oracle_dahil_aile"] = bool((lo > 0 or hi < 0) and SON_K[a]["holm_p_oracle_dahil"] < 0.05)

    # ---------------- P4 sınıfı (tahlil-tur2 §1 / H05 kartı tanımları, kalibre, alt1000 ölçeği)
    SF_ORT_ALT = float(np.mean([SFm_alt[u].mean() for u in ALTB]))
    acc_sab = {v: {t: {u: float(LLM[v][t][u].mean()) for u in ALTB} for t in ("ham", "kal")} for v in SABLONLAR}
    for v in SABLONLAR:
        for t in ("ham", "kal"):
            acc_sab[v][t]["ort"] = float(np.mean([acc_sab[v][t][u] for u in ALTB]))

    def sinif(vs):
        kal_o = [acc_sab[v]["kal"]["ort"] for v in vs]
        duyarli = any(x >= SF_ORT_ALT for x in kal_o)
        e3_ort = sum(1 for x in kal_o if SF_ORT_ALT > x)
        e3_set = {u: sum(1 for v in vs if SFm_alt[u].mean() > acc_sab[v]["kal"][u]) for u in ALTB}
        saglam = e3_ort == len(vs) and all(e3_set[u] == len(vs) for u in ALTB)
        lit = e3_ort == len(vs) and e3_set["trec"] == len(vs) and e3_set["cr"] == len(vs)
        s = "DUYARLI" if duyarli else ("SAĞLAM" if saglam else "SET-DUYARLI")
        dham = [SON_K[f"P4_{v}_ham"]["delta_ort_puan"] for v in vs]; dkal = [SON_K[f"P4_{v}_kal"]["delta_ort_puan"] for v in vs]
        hamo = [acc_sab[v]["ham"]["ort"] for v in vs]
        return {"sablonlar": vs, "sinif": s, "duyarli_girdi": duyarli, "e3_ort": e3_ort, "e3_set": e3_set,
                "kart_saglam_metni": lit, "delta_ham": {"medyan": median(dham), "min": min(dham), "max": max(dham)},
                "delta_kal": {"medyan": median(dkal), "min": min(dkal), "max": max(dkal)},
                "ham_ort_maxmin_puan": 100 * (max(hamo) - min(hamo)), "kal_ort_maxmin_puan": 100 * (max(kal_o) - min(kal_o)),
                "ham_ort_std_puan": 100 * pstdev(hamo), "kal_ort_std_puan": 100 * pstdev(kal_o),
                "ga_0_kapsayan_kal": [v for v in vs if SON_K[f"P4_{v}_kal"]["ga95_puan"][0] <= 0 <= SON_K[f"P4_{v}_kal"]["ga95_puan"][1]],
                "ga_0_kapsayan_ham": [v for v in vs if SON_K[f"P4_{v}_ham"]["ga95_puan"][0] <= 0 <= SON_K[f"P4_{v}_ham"]["ga95_puan"][1]]}
    P4 = {"sf_ort_alt1000": SF_ORT_ALT, "acc": acc_sab, "bes_sablon_kart": sinif(SABLONLAR),
          "v1_v4_oracle_haric": sinif([v for v in SABLONLAR if v != ORACLE]),
          "v1_sira_kal_5te": 1 + sorted(SABLONLAR, key=lambda v: -acc_sab[v]["kal"]["ort"]).index("v1"),
          "v1_sira_ham_5te": 1 + sorted(SABLONLAR, key=lambda v: -acc_sab[v]["ham"]["ort"]).index("v1")}

    # ---------------- S1 val→test
    def seed_acc(D, bs):
        return [{u: float(D[k][u].mean()) for u in bs} for k in range(5)]
    S1 = []

    def s1_satir(ad, bkey, test_per, bs, ort_bant_key, ag_bant_key):
        vb = bant[bkey]["val"]; bb = bant[bkey]["bant"]
        r = {"satir": ad, "set": {}}
        for u in bs:
            st = "agnews" if u == "ag1000" else u
            tv = [x[u] for x in test_per]; tm = float(np.mean(tv))
            if u == "ag1000" and ag_bant_key and ag_bant_key in bant[bkey]:
                lo, hi = bant[bkey][ag_bant_key][:2]
            else:
                lo, hi = bb[st][:2]
            r["set"][u] = {"val": vb[st][0], "test": tm, "val_eksi_test_puan": 100 * (vb[st][0] - tm),
                           "bant": [lo, hi], "test_ort_bantta": bool(lo <= tm <= hi),
                           "bant_disi_seed": int(sum(1 for x in tv if not (lo <= x <= hi))), "yon": ("yukarı" if tm > hi else ("aşağı" if tm < lo else "-"))}
        to = [float(np.mean([x[u] for u in bs])) for x in test_per]; tm = float(np.mean(to))
        lo, hi = bant[bkey][ort_bant_key][:2] if ort_bant_key in bant[bkey] else (float("nan"), float("nan"))
        r["ort"] = {"val": vb["ort"][0], "test": tm, "test_seed_std": (stdev(to) if len(to) > 1 else 0.0),
                    "val_eksi_test_puan": 100 * (vb["ort"][0] - tm), "bant": [lo, hi],
                    "test_ort_bantta": bool(lo <= tm <= hi) if not math.isnan(lo) else None,
                    "bant_disi_seed": int(sum(1 for x in to if not (lo <= x <= hi))) if not math.isnan(lo) else None,
                    "not": ("val ort tam val (AG 500); test ort AG alt1000" if "ag1000" in bs else "")}
        S1.append(r)
    s1_satir("SF-8 (5 seed)", "SF", seed_acc(SF, TAM), TAM, "bant_ort", None)
    s1_satir("H03 (5 seed)", "H03", seed_acc(H03, TAM), TAM, "bant_ort", None)
    s1_satir("H01 kalibre U400 (5 alt küme)", "H01", seed_acc(H01, TAM), TAM, "bant_ort", None)
    for t in ("ham", "kal"):
        s1_satir(f"LLM v1 {t} (tam)", f"v1_{t}", [{u: float(LLM['v1'][t][u].mean()) for u in TAM}], TAM, "bant_ort", None)
    s1_satir("SF-8 (alt1000)", "SF", seed_acc({k: alt(SF[k]) for k in range(5)}, ALTB), ALTB, "bant_ort_alt1000", "bant_agnews_alt1000")
    for v in SABLONLAR:
        for t in ("ham", "kal"):
            kb = f"{v}_{t}"
            s1_satir(f"LLM {v} {t} (alt1000)" + (" [oracle-şablon]" if v == ORACLE else ""), kb,
                     [{u: float(LLM[v][t][u].mean()) for u in ALTB}], ALTB,
                     "bant_ort_alt1000" if v == "v1" else "bant_ort", "bant_agnews_alt1000" if v == "v1" else None)

    # ---------------- S2 H01 alt kümeler arası
    h01_o = [float(np.mean([H01[k][u].mean() for u in TAM])) for k in range(5)]
    S2 = {"h01_test_acc_ort_alt_kume": h01_o, "std_puan": 100 * stdev(h01_o), "min": min(h01_o), "max": max(h01_o),
          "set_std_puan": {u: 100 * stdev([float(H01[k][u].mean()) for k in range(5)]) for u in TAM},
          "karsilastirma_sf_seed_std_puan": 100 * stdev([float(np.mean([SF[k][u].mean() for u in TAM])) for k in range(5)]),
          "karsilastirma_h03_seed_std_puan": 100 * stdev([float(np.mean([H03[k][u].mean() for u in TAM])) for k in range(5)]),
          "h01_ham_test_acc_ort": float(np.mean([H01ham[0][u].mean() for u in TAM]))}
    # ---------------- S3 TREC açığı
    S3 = {"val_referans": "tahlil-tur2 §3c: kalibre 5/5 şablonda SF > LLM (+5.8…+16.6)"}
    for t in ("kal", "ham"):
        satir = {v: SON_K[f"P4_{v}_{t}"]["set"]["trec"] for v in SABLONLAR}
        S3[t] = {"sablon": satir, "pozitif_nokta": sum(1 for v in SABLONLAR if satir[v]["delta_puan"] > 0),
                 "ga_0_disinda_pozitif": sum(1 for v in SABLONLAR if satir[v]["ga95_puan"][0] > 0),
                 "min": min(satir[v]["delta_puan"] for v in SABLONLAR), "max": max(satir[v]["delta_puan"] for v in SABLONLAR)}
    # ---------------- S4 topluluk
    S4 = {"acc": {u: float(ENS[u].mean()) for u in ALTB}, "ort": float(np.mean([ENS[u].mean() for u in ALTB])),
          "sf_eksi_ens": SON_K["S4_ens_kal"], "ens_eksi_v1kal": SON_K["E_ens_vs_v1kal"],
          "sablon_kal_ort": {v: acc_sab[v]["kal"]["ort"] for v in SABLONLAR},
          "kalibre_argmax_pred_kal_eslesme_min": min(eslesme_kal.values()), "not": "keşifsel, ön-kayıtlı; karar kuralına girmez; val'de hesaplanmadı"}
    S4["sira_5_sablon_icinde"] = 1 + sum(1 for v in SABLONLAR if acc_sab[v]["kal"]["ort"] > S4["ort"])
    # ---------------- S5 literatür
    S5 = {}
    for st in ("cr", "agnews"):
        x = [100 * float(SF[k][st].mean()) for k in range(5)]
        mu, sd = mean(x), stdev(x)
        S5[st] = {"bizim_test": {"ort": mu, "std": sd, "seed": x}, "cipa": {}}
        for kay, (lm, ls) in CIPA[st].items():
            S5[st]["cipa"][kay] = {"ort": lm, "std": ls, "fark_puan": mu - lm, "bizim_ort_lit_1sd_icinde": bool(abs(mu - lm) <= ls),
                                   "z_kaba": (mu - lm) / math.sqrt(sd ** 2 + ls ** 2)}
    S5["not"] = "literatür: 10 (Tunstall) / 20 (Pauli) eğitim örneklemi; bizde 5 seed, aynı N=8, setfit 1.2.0, mpnet; TREC 6 kaba sınıf, SST-2 çıpasız"

    # ---------------- EK (plan dışı, duyarlılık): iki düzeyli bootstrap (seed + örnek), ayrı rng (SEED+1)
    rng2 = np.random.default_rng(SEED + 1)
    VEC = {}
    for k in range(5):
        for ad_, D_ in (("SF", SF), ("H03", H03), ("H01", H01)):
            VEC[(ad_, k)] = {**{u: D_[k][u].astype(float) for u in TAM}, "ag1000": D_[k]["agnews"][ALT].astype(float)}
    for v in SABLONLAR:
        for t in ("ham", "kal"):
            VEC[(v, t)] = {u: LLM[v][t][u].astype(float) for u in LLM[v][t]}
    VEC[("ENS",)] = {u: ENS[u].astype(float) for u in ALTB}
    RM = {}
    for u in birim_sira:
        n = len(gold[u]); ilgili = [key for key in VEC if u in VEC[key]]
        out = {key: np.empty(B) for key in ilgili}
        for c0 in range(0, B, CH):
            idx = rng2.integers(0, n, size=(min(CH, B - c0), n))
            for key in ilgili:
                out[key][c0:c0 + idx.shape[0]] = VEC[key][u][idx].mean(1)
        for key in ilgili:
            RM[(key, u)] = out[key]
    SD = rng2.integers(0, 5, size=(B, 5))
    W = np.stack([np.bincount(r, minlength=5) for r in SD]) / 5.0

    def kol(ad_, u):
        if ad_ in ("SF", "H03", "H01"):
            return sum(W[:, k] * RM[((ad_, k), u)] for k in range(5))
        return RM[(ad_, u)]
    IKI = {}
    tanim = {"P1": ("SF", ("v1", "ham"), TAM), "P2": ("SF", "H01", TAM), "P3a": ("H03", ("v1", "ham"), TAM), "P3b": ("H03", "SF", TAM),
             "S4_ens_kal": ("SF", ("ENS",), ALTB)}
    for v in SABLONLAR:
        for t in ("ham", "kal"):
            tanim[f"P4_{v}_{t}"] = ("SF", (v, t), ALTB)
    for ad_, (a_, b_, bs_) in tanim.items():
        dist = np.mean([kol(a_, u) - kol(b_, u) for u in bs_], axis=0)
        IKI[ad_] = {"ga95_puan": [100 * float(np.percentile(dist, 2.5)), 100 * float(np.percentile(dist, 97.5))], "p_boot": p_boot(dist)}
    adj2 = holm([IKI[a]["p_boot"] for a in aile])
    for a, p in zip(aile, adj2):
        lo, hi = IKI[a]["ga95_puan"]; IKI[a]["holm_p"] = p; IKI[a]["anlamli"] = bool((lo > 0 or hi < 0) and p < 0.05)
    # seed düzeyi eşleştirilmiş t (leaderboard ile aynı mantık; yalnız iki çok-seed'li kol)
    def seed_ort(D_, bs_):
        return [float(np.mean([D_[k][u].mean() for u in bs_])) for k in range(5)]
    IKI["_seed_t"] = {"P2": float(stats.ttest_rel(seed_ort(SF, TAM), seed_ort(H01, TAM)).pvalue),
                      "P3b": float(stats.ttest_rel(seed_ort(H03, TAM), seed_ort(SF, TAM)).pvalue)}

    # ---------------- EK (plan dışı, keşifsel teşhis): TREC val→test sınıf karışımı
    gv = np.array([json.loads(x)["label"] for x in (DATA / "trec" / "val.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()])
    gt = gold["trec"]; Kt = int(max(gt.max(), gv.max())) + 1
    p_val = np.bincount(gv, minlength=Kt) / len(gv); p_test = np.bincount(gt, minlength=Kt) / len(gt)

    def trec_satir(c):
        rec = np.array([c[gt == k].mean() for k in range(Kt)])
        return {"test_acc": float(c.mean()), "val_karisimiyla_test_acc": float((rec * p_val).sum()), "recall_test": rec.tolist()}
    TK = {"sinif_orani_val": p_val.tolist(), "sinif_orani_test": p_test.tolist(),
          "tv_val_test": float(0.5 * np.abs(p_val - p_test).sum()), "satir": {}}
    TK["satir"]["SF-8"] = trec_satir(SFm["trec"]); TK["satir"]["H03"] = trec_satir(H03m["trec"]); TK["satir"]["H01"] = trec_satir(H01m["trec"])
    for v in SABLONLAR:
        for t in ("ham", "kal"):
            TK["satir"][f"{v}_{t}"] = trec_satir(LLM[v][t]["trec"].astype(float))
    sfv = TK["satir"]["SF-8"]["val_karisimiyla_test_acc"]
    for k_, r_ in TK["satir"].items():
        r_["sf_eksi_bu_val_karisimi_puan"] = 100 * (sfv - r_["val_karisimiyla_test_acc"])
        r_["sf_eksi_bu_test_puan"] = 100 * (TK["satir"]["SF-8"]["test_acc"] - r_["test_acc"])
    TK["not"] = "keşifsel; test sınıf recall'ları val sınıf oranlarıyla ağırlıklandırılır (yalnız sınıf karışımı kaymasını ayıklar; sınıf-içi kaymayı değil). Karar kuralına girmez."

    # ---------------- val Δ referansı (S1'in karşılaştırma düzeyi)
    vo = lambda k: bant[k]["val"]["ort"][0]  # noqa: E731
    VAL_D = {"P1": vo("SF") - vo("v1_ham"), "P2": vo("SF") - vo("H01"), "P3a": vo("H03") - vo("v1_ham"), "P3b": vo("H03") - vo("SF")}
    for v in SABLONLAR:
        for t in ("ham", "kal"):
            VAL_D[f"P4_{v}_{t}"] = vo("SF") - vo(f"{v}_{t}")
    for a, dv in VAL_D.items():
        SON_K[a]["val_delta_puan"] = 100 * dv

    # ---------------- ablasyon.csv
    abl = ablasyon(G, LLM, H01, H01ham, ALTB, TAM)

    OUT = {"_uretim": {"betik": "varyantlar/K5_test/k5_analiz.py", "tarih": time.strftime("%Y-%m-%d %H:%M"), "B": B, "seed": SEED,
                       "bootstrap": "örnek yeniden örnekleme, set içinde tabakalı, ortak yeniden örnekler (birim sırası sst2,cr,trec,agnews,ag1000; 500'lük bloklar), np.random.default_rng(20261019)",
                       "p_boot": "iki yönlü yüzdelik: 2·min(#Δ*≤0+1, #Δ*≥0+1)/(B+1)",
                       "holm_aile": aile, "sure_sn": None},
           "kosumlar": run_ad, "dislanan_kosumlar": dislanan,
           "tutarlilik": {"metrics_preds_max_fark": max(f for *_, f in tutarlilik), "n_kontrol": len(tutarlilik),
                          "kal_argmax_eslesme": eslesme_kal},
           "karsilastirmalar": SON_K, "P4": P4, "S1": S1, "S2": S2, "S3": S3, "S4": S4, "S5": S5, "EK_trec_karisim": TK, "EK_iki_duzey_bootstrap": IKI, "ablasyon_satir": len(abl)}
    OUT["_uretim"]["sure_sn"] = round(time.time() - t0, 1)
    (SON / "k5-test-sonuc.json").write_text(json.dumps(OUT, ensure_ascii=False, indent=1), encoding="utf-8")
    md_yaz(OUT)
    print(f"tamam: {OUT['_uretim']['sure_sn']} s; tutarlılık max fark {OUT['tutarlilik']['metrics_preds_max_fark']:.2e}; ablasyon {len(abl)} satır")


# ------------------------------------------------------------------ ablasyon
def val_kosumlari():
    G = {}
    for d in sorted(RUNS.iterdir()):
        cfg, done = d / "config.json", d / ".done"
        if not (cfg.exists() and done.exists()):
            continue
        c = jread(cfg); j = jread(done)
        if str(c.get("varyant", "")).endswith("-test") or j.get("rc") != 0 or str(c.get("asama")) in ("1", "2"):
            continue
        G.setdefault(c["varyant"], {}).setdefault(int(c["seed"]), []).append(d)
    return G


def ablasyon(GT, LLM, H01, H01ham, ALTB, TAM):
    GV = val_kosumlari()
    rows = []

    def m_of(v, s):
        L = GV[v][s]
        return jread(L[-1] / "metrics.json"), L[-1].name, len(L)

    def seri(v, anahtar):
        out, adlar = {}, []
        for s in sorted(GV.get(v, {})):
            m, ad, _ = m_of(v, s)
            if anahtar in m:
                out[s] = m[anahtar]; adlar.append(ad)
        return out, adlar

    def satir(split, aile, tam, abl_ad, geri, ref, deg, kaynak, notu=""):
        ortak = sorted(set(ref) & set(deg))
        r_o = mean(ref.values()); d_o = mean(deg.values())
        p = float("nan")
        if len(ortak) >= 3:
            dd = [deg[s] - ref[s] for s in ortak]
            p = 1.0 if all(abs(x) < 1e-12 for x in dd) else float(stats.ttest_rel([deg[s] for s in ortak], [ref[s] for s in ortak]).pvalue)
        rows.append({"split": split, "aile": aile, "tam_varyant": tam, "ablasyon": abl_ad, "geri_alinan": geri,
                     "n": len(deg), "ort": round(d_o, 6), "std": round(stdev(deg.values()), 6) if len(deg) > 1 else 0.0,
                     "ref_ort": round(r_o, 6), "delta_puan": round(100 * (d_o - r_o), 3),
                     "p_eslesmis_t": ("" if math.isnan(p) else round(p, 4)), "kaynak": kaynak, "not": notu})

    # SF zinciri (val)
    sf, sfr = seri("baseline_setfit", "val_acc_ort")
    for v, geri, notu in (("H02_hibrit_pl8", "(ekleme) +8 LLM sahte etiket/sınıf", "ÖLDÜR (tur 1)"),
                          ("H03_sifir_etiket_pl8", "8 gold → 8 LLM sahte etiket/sınıf (gold geri alındı)", "TUT öğretmen ekseni (tur 1)"),
                          ("H04_router_q10", "(ekleme) güven-kaskadı router q=0.10", "ÖLDÜR (tur 2)")):
        x, xr = seri(v, "val_acc_ort")
        satir("val", "SF zinciri", "baseline_setfit", v, geri, sf, x, ";".join(xr), notu)
    # H04 iç ablasyonlar (ref H04 tam)
    h4, h4r = seri("H04_router_q10", "val_acc_ort")
    for k, geri, notu in (("abl_ham_q10_val_acc_ort", "kalibrasyon (LLM bileşeni ham)", ""),
                          ("abl_u2000_q10_val_acc_ort", "U400_k → U2000 önsel", ""),
                          ("abl_yuzdelik_val_acc_ort", "q kuralı → yüzdelik eşik", ""),
                          ("abl_kal_llm_tek_val_acc_ort", "router → yalnız LLM (kal)", ""),
                          ("sf_val_acc_ort", "router → yalnız SF", "= ebeveyn"),
                          ("abl_etiketli_dev_val_acc_ort", "etiketsiz q → etiketli dev ile q", "8-etiket önermesi DIŞI (≈150–250 etiket)"),
                          ("oracle_val_acc_ort", "seçici → oracle", "tavan; uygulanamaz")):
        x, _ = seri("H04_router_q10", k)
        satir("val", "H04 iç", "H04_router_q10", k.replace("_val_acc_ort", ""), geri, h4, x, ";".join(h4r), notu)
    for q in ("q005", "q015", "q020", "q025", "q030", "q040", "q050", "q100"):
        x, _ = seri("H04_router_q10", f"abl_egri_kal_{q}_val_acc_ort")
        satir("val", "H04 q eğrisi", "H04_router_q10", f"egri_kal_{q}", f"q=0.10 → {q}", h4, x, ";".join(h4r), "post-hoc eğri; seçim yapılmadı")
    # H01 iç ablasyonlar (ref H01 U400 log-ortalama)
    h1, h1r = seri("H01_llm_kalib_u400", "val_acc_ort")
    for k, geri in (("val_acc_ham_ort", "kalibrasyon kaldırıldı (= baseline_llm0)"), ("abl_aritmetik_val_acc_ort", "log-ortalama → aritmetik ortalama (A1)"),
                    ("abl_icerikserbest_val_acc_ort", "U önseli → içerik-serbest önsel (A2)"), ("abl_u10_val_acc_ort", "U400 → U10 (A3)"),
                    ("abl_u50_val_acc_ort", "U400 → U50 (A3)"), ("abl_u100_val_acc_ort", "U400 → U100 (A3)"), ("abl_u2000_val_acc_ort", "U400 → U2000 (A3)")):
        x, _ = seri("H01_llm_kalib_u400", k)
        satir("val", "H01 iç", "H01_llm_kalib_u400", k.replace("_val_acc_ort", "").replace("val_acc_", ""), geri, h1, x, ";".join(h1r))
    x, _ = seri("H01_llm_kalib_u400", "abl_negkontrol_delta_agnews")
    rows.append({"split": "val", "aile": "H01 iç", "tam_varyant": "H01_llm_kalib_u400", "ablasyon": "negkontrol_delta_agnews",
                 "geri_alinan": "AG önseli SST-2 U400 metninden (negatif kontrol e)", "n": len(x), "ort": round(mean(x.values()), 6),
                 "std": round(stdev(x.values()), 6), "ref_ort": "", "delta_puan": round(100 * mean(x.values()), 3), "p_eslesmis_t": "",
                 "kaynak": ";".join(h1r), "not": "kart eşiği Δ_neg < +20 puan; ≥ +20 → İNCELE-teşhisli"})
    # H05 (val, n=1 deterministik): kalibrasyon geri alındı, şablon başına
    bant = jread(HERE / "beklenti_bantlari.json")
    for v in SABLONLAR:
        rk = {0: bant[f"{v}_kal"]["val"]["ort"][0]}; rh = {0: bant[f"{v}_ham"]["val"]["ort"][0]}
        satir("val", "H05 kalibrasyon", f"LLM {v} kal", f"{v}_ham", "kalibrasyon (U0[:100]) kaldırıldı", rk, rh,
              "varyantlar/K5_test/beklenti_bantlari.json (val koşumlarından)", "n=1 şablon, deterministik" + ("; oracle-şablon" if v == ORACLE else ""))
    # test: kalibrasyon ablasyonu (yeni koşum yok; test koşumlarının ham/kal çıktıları)
    ref = {k: float(np.mean([H01[k][u].mean() for u in TAM])) for k in range(5)}
    deg = {k: float(np.mean([H01ham[k][u].mean() for u in TAM])) for k in range(5)}
    satir("test", "H01 kalibrasyon", "H01_llm_kalib_u400-test", "ham", "kalibrasyon kaldırıldı", ref, deg,
          ";".join(GT[("H01_llm_kalib_u400-test", k)].name for k in range(5)), "4 set tam; ham 5 alt kümede özdeş (= v1 ham)")
    for v in SABLONLAR:
        rk = {0: float(np.mean([LLM[v]["kal"][u].mean() for u in ALTB]))}; rh = {0: float(np.mean([LLM[v]["ham"][u].mean() for u in ALTB]))}
        satir("test", "H05 kalibrasyon", f"LLM {v} kal", f"{v}_ham", "kalibrasyon (U0[:100]) kaldırıldı", rk, rh,
              (GT[("baseline_llm0-test", 0)] if v == "v1" else GT[(f"H05_prompt_{v}-test", 0)]).name,
              "alt1000 ölçeği; n=1" + ("; oracle-şablon" if v == ORACLE else ""))
    alanlar = list(rows[0].keys())
    with open(SON / "ablasyon.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=alanlar); w.writeheader(); w.writerows(rows)
    return rows


# ------------------------------------------------------------------ markdown
def f2(x, n=2):
    return f"{x:+.{n}f}"


def md_yaz(O):
    K = O["karsilastirmalar"]
    L = ["# K5 test sonuçları (ön-kayıtlı plan `sonuclar/k5-test-plani.md` §5)", "",
         f"*Üretim: `{O['_uretim']['betik']}` · {O['_uretim']['tarih']} · {O['_uretim']['sure_sn']} s CPU. Bu dosyadaki tüm sayılar betik çıktısıdır "
         "(`sonuclar/k5-test-sonuc.json`). Bootstrap B=10 000, seed 20261019, set içi tabakalı, makro Δ; %95 yüzdelik GA. "
         "Puan = yüzde puanı. Δ > 0 = ilk kol önde.*", "",
         f"Geçerli koşum: 20 (k5-test-v2…v5, aşama 3, rc=0). Dışlanan aşama-3 yarımları: "
         + ", ".join(f"`{d['run']}` (rc={d['rc']})" for d in O["dislanan_kosumlar"]) + ".",
         f"Tutarlılık: preds'ten yeniden hesaplanan doğruluk ↔ metrics.json, {O['tutarlilik']['n_kontrol']} kontrol, max |fark| = "
         f"{O['tutarlilik']['metrics_preds_max_fark']:.1e}. Kalibre argmax(S−b) ↔ `pred_kal` eşleşmesi min = "
         f"{min(O['tutarlilik']['kal_argmax_eslesme'].values()):.4f}.", "",
         "## 1. Birincil aile (Holm, α=0.05, iki yönlü)", "",
         "| # | karşılaştırma | ölçek | test Δ_ort [%95 GA] | val Δ_ort | p_boot | Holm-p | McNemar anlamlı seed (p_max) | Holm(McNemar p_max) | **anlamlı** |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for a in O["_uretim"]["holm_aile"] + ["P4_v5_ham", "P4_v5_kal"]:
        r = K[a]; lo, hi = r["ga95_puan"]
        hp = f"{r['holm_p']:.4g}" if "holm_p" in r else f"aile dışı (dahil olsa {r['holm_p_oracle_dahil']:.4g})"
        hm = f"{r['holm_p_mcnemar_max']:.3g}" if "holm_p_mcnemar_max" in r else "—"
        an = ("**EVET**" if r["anlamli"] else "hayır") if "anlamli" in r else f"— (oracle; dahil olsa {'evet' if r['anlamli_oracle_dahil_aile'] else 'hayır'})"
        L.append(f"| {a} | {r['aciklama']} | {r['olcek']} | **{f2(r['delta_ort_puan'])}** [{f2(lo)}, {f2(hi)}] | {f2(r.get('val_delta_puan', float('nan')))} | "
                 f"{r['p_boot']:.2g} | {hp} | {r['mcnemar_anlamli_seed']}/5 ({r['mcnemar_p_max']:.2g}) | {hm} | {an} |")
    L += ["", "*p_boot: bootstrap dağılımından iki yönlü yüzdelik p (en küçük çözünürlük 2/10001 ≈ 2.0e-4). Holm ailesi 12 hipotez: P1, P2, P3a, P3b, "
          "P4 v1–v4 × {ham, kal}; v5 oracle-şablon aile dışı (Sapma S-1, aşağıda). McNemar sütunu: 5 seed'in kaçında p<0.05, parantezde en büyük p.*", "",
          "### 1a. Set başı Δ (puan, [%95 GA]); a / b doğrulukları", ""]
    L.append("| # | " + " | ".join(["SST-2", "CR", "TREC", "AG (tam ya da alt1000)"]) + " | a ort | b ort |")
    L.append("|---|---|---|---|---|---|---|")
    for a in ["P1", "P2", "P3a", "P3b"] + [f"P4_{v}_{t}" for v in SABLONLAR for t in ("ham", "kal")] + ["S4_ens_kal", "E_v1kal_tam", "E_5sablon_ort_kal", "E_4sablon_ort_kal", "E_ens_vs_v1kal", "E_H01_vs_v1ham", "E_H03_vs_H01"]:
        r = K[a]; hucre = []
        for u in r["set"]:
            s = r["set"][u]; hucre.append(f"{f2(s['delta_puan'], 1)} [{f2(s['ga95_puan'][0], 1)}, {f2(s['ga95_puan'][1], 1)}]")
        L.append(f"| {a} | " + " | ".join(hucre) + f" | {r['a_acc_ort']:.4f} | {r['b_acc_ort']:.4f} |")
    L += ["", "### 1b. McNemar seed başı (b = yalnız ilk kol doğru, c = yalnız ikinci kol doğru)", "",
          "| # | n | s0 | s1 | s2 | s3 | s4 |", "|---|---|---|---|---|---|---|"]
    for a in ["P1", "P2", "P3a", "P3b"] + [f"P4_{v}_{t}" for v in SABLONLAR for t in ("ham", "kal")] + ["S4_ens_kal"]:
        r = K[a]
        L.append(f"| {a} | {r['mcnemar_n']} | " + " | ".join(f"{x['b']}/{x['c']} p={x['p']:.2g}" for x in r["mcnemar"]) + " |")
    P4 = O["P4"]
    L += ["", "## 2. P4 — şablon dağılımı (alt1000 ölçeği: SST-2/CR/TREC tam + AG alt1000)", "",
          f"SF-8 ort (alt1000) = {P4['sf_ort_alt1000']:.4f}. v1 sırası (5 şablon içinde): ham {P4['v1_sira_ham_5te']}/5, kal {P4['v1_sira_kal_5te']}/5.", "",
          "| şablon | SST-2 ham/kal | CR ham/kal | TREC ham/kal | AG1000 ham/kal | **ort ham** | **ort kal** |", "|---|---|---|---|---|---|---|"]
    for v in SABLONLAR:
        a = P4["acc"][v]
        L.append(f"| {v}{' (oracle-şablon)' if v == ORACLE else ''} | " + " | ".join(f"{a['ham'][u]:.3f}/{a['kal'][u]:.3f}" for u in ["sst2", "cr", "trec", "ag1000"])
                 + f" | {a['ham']['ort']:.4f} | {a['kal']['ort']:.4f} |")
    for k, bas in (("bes_sablon_kart", "5 şablon (kart tanımı; v5 oracle dahil)"), ("v1_v4_oracle_haric", "v1–v4 (oracle hariç, duyarlılık özeti)")):
        s = P4[k]
        L += ["", f"**{bas}: sınıf = {s['sinif']}** (öncelik DUYARLI > SET-DUYARLI > SAĞLAM; kartın SAĞLAM metni ort+TREC+CR → {s['kart_saglam_metni']}). "
              f"E3: ort {s['e3_ort']}/{len(s['sablonlar'])}; set " + ", ".join(f"{u} {n}/{len(s['sablonlar'])}" for u, n in s["e3_set"].items()) + ".",
              f"Δ ham medyan {f2(s['delta_ham']['medyan'])} (min {f2(s['delta_ham']['min'])}, max {f2(s['delta_ham']['max'])}); "
              f"Δ kal medyan {f2(s['delta_kal']['medyan'])} (min {f2(s['delta_kal']['min'])}, max {f2(s['delta_kal']['max'])}). "
              f"Ham ort max−min {s['ham_ort_maxmin_puan']:.2f} (std {s['ham_ort_std_puan']:.2f}); kal max−min {s['kal_ort_maxmin_puan']:.2f} (std {s['kal_ort_std_puan']:.2f}). "
              f"GA 0'ı kapsayan: kal {s['ga_0_kapsayan_kal'] or 'yok'}, ham {s['ga_0_kapsayan_ham'] or 'yok'}."]
    L += ["", "## 3. İkincil (raporlanır, karar değil)", "", "### S1 — val→test (val − test, puan; + = düşüş; bant = K5 beklenti bandı)", "",
          "| satır | SST-2 | CR | TREC | AG | **ort** (test; bant) | bant dışı |", "|---|---|---|---|---|---|---|"]
    for r in O["S1"]:
        h = []; disi = []
        for u, s in r["set"].items():
            h.append(f"{s['val']:.3f}→{s['test']:.3f} ({f2(s['val_eksi_test_puan'], 1)})")
            if not s["test_ort_bantta"]:
                disi.append(f"{u} {s['yon']}")
        o = r["ort"]
        if o["test_ort_bantta"] is False:
            disi.append("ort " + ("yukarı" if o["test"] > o["bant"][1] else "aşağı"))
        L.append(f"| {r['satir']} | " + " | ".join(h) + f" | {o['val']:.4f}→{o['test']:.4f} ({f2(o['val_eksi_test_puan'], 2)}); [{o['bant'][0]:.3f}, {o['bant'][1]:.3f}] | {', '.join(disi) or '—'} |")
    S2 = O["S2"]
    L += ["", "### S2 — H01 alt kümeler arası test std", "",
          f"test_acc_ort (U400_0..4): {', '.join(f'{x:.4f}' for x in S2['h01_test_acc_ort_alt_kume'])}; std {S2['std_puan']:.2f} puan "
          f"(set: " + ", ".join(f"{u} {x:.2f}" for u, x in S2["set_std_puan"].items()) + f"). Karşılaştırma: SF seed std {S2['karsilastirma_sf_seed_std_puan']:.2f}, H03 seed std {S2['karsilastirma_h03_seed_std_puan']:.2f}. "
          f"H01 ham (kalibrasyonsuz) test_acc_ort {S2['h01_ham_test_acc_ort']:.4f}."]
    S3 = O["S3"]
    L += ["", "### S3 — TREC açığı (SF − LLM, TREC, puan [%95 GA])", "", "| | " + " | ".join(SABLONLAR) + " | >0 nokta | GA>0 |", "|---|---|---|---|---|---|---|---|"]
    for t in ("kal", "ham"):
        s = S3[t]
        L.append(f"| {t} | " + " | ".join(f"{f2(s['sablon'][v]['delta_puan'], 1)} [{f2(s['sablon'][v]['ga95_puan'][0], 1)}, {f2(s['sablon'][v]['ga95_puan'][1], 1)}]" for v in SABLONLAR)
                 + f" | {s['pozitif_nokta']}/5 | {s['ga_0_disinda_pozitif']}/5 |")
    L.append(f"\nVal referansı: {S3['val_referans']}.")
    S4 = O["S4"]; e = S4["sf_eksi_ens"]; e2 = S4["ens_eksi_v1kal"]
    L += ["", "### S4 — seçimsiz 5-şablon kalibre topluluğu (keşifsel, ön-kayıtlı; 0 CPU)", "",
          f"Topluluk doğruluğu: " + ", ".join(f"{u} {x:.4f}" for u, x in S4["acc"].items()) + f"; **ort {S4['ort']:.4f}** (5 şablon kalibre ort'ları içinde sırası {S4['sira_5_sablon_icinde']}/6). "
          f"SF − topluluk = {f2(e['delta_ort_puan'])} [{f2(e['ga95_puan'][0])}, {f2(e['ga95_puan'][1])}] (McNemar anlamlı seed {e['mcnemar_anlamli_seed']}/5); "
          f"topluluk − v1 kal = {f2(e2['delta_ort_puan'])} [{f2(e2['ga95_puan'][0])}, {f2(e2['ga95_puan'][1])}]. Karar kuralına girmez."]
    S5 = O["S5"]
    L += ["", "### S5 — literatür çıpası (SF-8 test, %; 5 seed)", "", "| set | bizim ort ± std | Tunstall 2022 | fark | Pauli 2023 | fark |", "|---|---|---|---|---|---|"]
    for st in ("cr", "agnews"):
        s = S5[st]; t = s["cipa"]["Tunstall2022"]; p = s["cipa"]["Pauli2023"]
        L.append(f"| {st} | {s['bizim_test']['ort']:.2f} ± {s['bizim_test']['std']:.2f} | {t['ort']} ± {t['std']} | {f2(t['fark_puan'])} | {p['ort']} ± {p['std']} | {f2(p['fark_puan'])} |")
    L.append(f"\n{S5['not']}.")
    TK = O["EK_trec_karisim"]
    L += ["", "## 4. EK (plan dışı, keşifsel teşhis) — TREC val→test sınıf karışımı", "",
          "Sınıf oranı val / test (etiket 0 desc, 1 ent, 2 abbr, 3 hum, 4 num, 5 loc): " + ", ".join(f"{a:.3f}/{b:.3f}" for a, b in zip(TK["sinif_orani_val"], TK["sinif_orani_test"]))
          + f"; TV(val, test) = {TK['tv_val_test']:.3f}.", "",
          "| satır | test acc | test recall'ları val karışımıyla | SF − bu (test) | SF − bu (val karışımı) | recall (sınıf 0..5) |", "|---|---|---|---|---|---|"]
    for k_, r_ in TK["satir"].items():
        L.append(f"| {k_} | {r_['test_acc']:.4f} | {r_['val_karisimiyla_test_acc']:.4f} | {f2(r_['sf_eksi_bu_test_puan'], 1)} | {f2(r_['sf_eksi_bu_val_karisimi_puan'], 1)} | "
                 + " ".join(f"{x:.2f}" for x in r_["recall_test"]) + " |")
    L.append(f"\n{TK['not']}")
    IK = O["EK_iki_duzey_bootstrap"]
    L += ["", "## 4b. EK (plan dışı, duyarlılık) — iki düzeyli bootstrap: seed (5'ten yerine koymalı, eşli k) + örnek (set içi)", "",
          "Planın bootstrap'ı örnek başı 5-seed ORTALAMA doğruluğu yeniden örnekler; seed varyansı (SF std "
          f"{O['S2']['karsilastirma_sf_seed_std_puan']:.2f} puan) GA'ya girmez. Bu tablo onu ekler (rng seed 20261020; Holm aynı 12'li aile).", "",
          "| # | plan GA | iki düzeyli GA | iki düzeyli p | Holm-p | anlamlı (iki düzey) |", "|---|---|---|---|---|---|"]
    for a in O["_uretim"]["holm_aile"] + ["P4_v5_ham", "P4_v5_kal", "S4_ens_kal"]:
        r = K[a]; q = IK[a]
        L.append(f"| {a} | [{f2(r['ga95_puan'][0])}, {f2(r['ga95_puan'][1])}] | [{f2(q['ga95_puan'][0])}, {f2(q['ga95_puan'][1])}] | {q['p_boot']:.2g} | "
                 f"{q.get('holm_p', float('nan')):.3g} | {('EVET' if q['anlamli'] else 'hayır') if 'anlamli' in q else '— (aile dışı)'} |")
    L.append(f"\nSeed düzeyi eşleştirilmiş t (n=5): P2 p = {IK['_seed_t']['P2']:.3g}; P3b p = {IK['_seed_t']['P3b']:.3g}.")
    L += ["", "## 5. Sapma (2026-10-23, tahlilci; test görüldükten SONRA yazıldı, hiçbir karşılaştırmanın tanımını değiştirmez)", "",
          "- **S-1 (Holm ailesinin somutlaştırılması).** Plan \"birincil aile P1–P4, Holm\" diyor; P4'ün kaç hipotez saydığını ve Holm'a hangi p'nin "
          "girdiğini yazmıyor. Uygulama: her karşılaştırmanın p'si = Δ_ort bootstrap dağılımından iki yönlü yüzdelik p (GA ile aynı nesne); P4 = v1–v4 × {ham, kal} "
          "= 8 hipotez → aile 12. v5 (oracle-şablon) plan gereği ana sayı olmadığından aile dışı; 'dahil olsa' sütunu verildi. Duyarlılık: aynı aile McNemar'ın "
          "seed-başı en büyük p'siyle Holm'lanınca (sütun 'Holm(McNemar p_max)') hüküm değişen satırlar 1. tabloda görülebilir.",
          "- **S-2 (uygulama ayrıntısı).** Bootstrap yeniden örnekleri tüm karşılaştırmalarda ortaktır (birim sırası sabit, tek rng); plan bu konuda sessiz.",
          "- **S-3 (ek analizler).** `E_*` satırları, §4 TREC karışım teşhisi ve §4b iki düzeyli bootstrap plan dışıdır (duyarlılık/betimsel); "
          "ön-kayıtlı hüküm 1. tablodaki 'anlamlı' sütunudur. §4b, ön-kayıtlı hükmün seed varyansına dayanıklılığını gösterir; ikisi ayrıştığında makale ikisini birlikte yazar.",
          "- **S-4 (kayıt).** `20261019-175555_H05_prompt_v3-test_s0` dizininde `.done` yok (günlük rc=96 diyor); geçerli kümeye zaten girmiyor, etki yok."]
    (SON / "k5-test-sonuc.md").write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
