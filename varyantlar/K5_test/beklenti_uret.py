# -*- coding: utf-8 -*-
"""beklenti_uret.py — kuyruk/k5-test.beklenti.json'u (ön-kayıt) VAL koşumlarından türetir. Test verisine dokunmaz.

Test aralıkları (aşama 3, İNCELE bandı): merkez = kolun val değeri (aşama-3 koşumlarından); yarı genişlik
  z · sqrt( σ_seed² (1 + 1/n_seed) + c(1−c)/n_val + c(1−c)/n_test ),  z = 3
(σ_seed: kolun val'deki seed/alt-küme std'si — deterministik LLM için 0; c(1−c)/n: binom örneklem SE²; val merkezinin
kendi örneklem hatası + test örneklem hatası). Alt sınır max(şans, ·), üst sınır min(KIRMIZI tam-FT tavanı, ·).
Ortalama (test_acc_ort) için: σ_ort² (1 + 1/n) + (1/16) Σ_s c_s(1−c_s)(1/n_val_s + 1/n_test_s).
Kullanım: $PY varyantlar/K5_test/beklenti_uret.py [--yaz]   (--yaz yoksa yalnız bantları basar; varsa dosyayı ÜZERİNE YAZMAZ)
"""
import argparse
import json
import math
import statistics as stt
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import k5_ortak as k5  # noqa: E402
from k5_ortak import oo, ortak  # noqa: E402
import sf_test_kos as sfk  # noqa: E402  (H03_EBEVEYN)
import h01_test as h1  # noqa: E402  (H01_EBEVEYN)

Z = 3.0
SET = ortak.SETLER
N_VAL = {"sst2": 500, "cr": 301, "trec": 500, "agnews": 500}
N_TEST = {"sst2": 1821, "cr": 753, "trec": 500, "agnews": 7600}
H05_RUN = {2: "20261018-213451_H05_prompt_v2_s0", 3: "20261019-001413_H05_prompt_v3_s0",
           4: "20261019-005627_H05_prompt_v4_s0", 5: "20261019-015540_H05_prompt_v5_s0"}
LLM0_RUN = "20261018-052349_baseline_llm0_s0"


def met(run):
    return json.loads((ortak.WS / "runs" / run / "metrics.json").read_text(encoding="utf-8"))


def kol(runs, anahtar="val_acc_{}"):
    M = [met(r) for r in runs]
    d = {}
    for s in SET:
        xs = [m[anahtar.format(s)] for m in M]
        d[s] = (stt.mean(xs), stt.stdev(xs) if len(xs) > 1 else 0.0, len(xs))
    o = [sum(m[anahtar.format(s)] for s in SET) / 4 for m in M]
    d["ort"] = (stt.mean(o), stt.stdev(o) if len(o) > 1 else 0.0, len(o))
    return d


def v1_kal():
    import numpy as np
    U0 = oo.u_alt_kume(0)[:100]
    d = {}
    for s in SET:
        Sv, iv = oo.onbellek_oku(oo.ONBELLEK_KALICI, s, "val")
        Su, iu = oo.onbellek_oku(oo.ONBELLEK_KALICI, s, "u2000")
        up = {int(u): j for j, u in enumerate(iu)}
        b = Su[[up[u] for u in U0]].mean(0)
        rows = ortak.jsonl_oku(ortak.DATA / s / "val.jsonl")
        g = [int(rows[int(i)]["label"]) for i in iv]
        d[s] = (ortak.metrikler(g, [int(x) for x in (Sv - b).argmax(1)], len(b))[0], 0.0, 1)
    d["ort"] = (sum(d[s][0] for s in SET) / 4, 0.0, 1)
    _ = np
    return d


def bant(c, sd, n, s, n_test):
    v = sd * sd * (1 + 1 / n) + c * (1 - c) / N_VAL[s] + c * (1 - c) / n_test
    h = Z * math.sqrt(v)
    return round(max(ortak.SANS[s], c - h), 4), round(min(k5.KIRMIZI[s], c + h), 4), round(h, 4)


def bant_ort(d, n_test):
    c, sd, n = d["ort"]
    v = sd * sd * (1 + 1 / n) + sum(d[s][0] * (1 - d[s][0]) * (1 / N_VAL[s] + 1 / n_test[s]) for s in SET) / 16
    h = Z * math.sqrt(v)
    return round(c - h, 4), round(c + h, 4), round(h, 4)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--yaz", action="store_true")
    a = ap.parse_args()
    K = {
        "SF": kol([oo.EBEVEYN_SF[k] for k in range(5)]),
        "H03": kol([sfk.H03_EBEVEYN[k] for k in range(5)]),
        "H01": kol([h1.H01_EBEVEYN[k] for k in range(5)]),
        "v1_ham": kol([LLM0_RUN]),
        "v1_kal": v1_kal(),
    }
    for v, r in H05_RUN.items():
        K[f"v{v}_ham"] = kol([r])
        K[f"v{v}_kal"] = kol([r], "kal_val_acc_{}")
    out = {}
    for ad, d in K.items():
        nt = dict(N_TEST)
        if ad[:2] in ("v2", "v3", "v4", "v5"):
            nt["agnews"] = 1000
        out[ad] = {"val": {s: [round(d[s][0], 4), round(d[s][1], 4), d[s][2]] for s in SET + ["ort"]},
                   "bant": {s: bant(d[s][0], d[s][1], d[s][2], s, nt[s]) for s in SET},
                   "bant_ort": bant_ort(d, nt)}
        if ad.startswith("v1"):
            out[ad]["bant_agnews_alt1000"] = bant(d["agnews"][0], 0.0, 1, "agnews", 1000)
            nt2 = dict(nt); nt2["agnews"] = 1000
            out[ad]["bant_ort_alt1000"] = bant_ort(d, nt2)
        if ad in ("SF", "H03", "H01"):
            out[ad]["bant_agnews_alt1000"] = bant(d["agnews"][0], d["agnews"][1], d["agnews"][2], "agnews", 1000)
            nt2 = dict(nt); nt2["agnews"] = 1000
            out[ad]["bant_ort_alt1000"] = bant_ort(d, nt2)
        print(ad, json.dumps(out[ad]["val"]), "\n   bant", json.dumps(out[ad]["bant"]), "ort", out[ad]["bant_ort"])
    (HERE / "beklenti_bantlari.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    return out


if __name__ == "__main__":
    main()
