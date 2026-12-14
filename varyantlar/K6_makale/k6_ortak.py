# -*- coding: utf-8 -*-
"""k6_ortak.py — K6 makale son-işlem betiklerinin ortak yardımcıları (makale için sonradan eklendi — deney-gelistirici).

Model çağrısı yok, yeni koşum yok. Geçerli test koşumu tanımı k5_analiz.gecerli_test_kosumlari'dan AYNEN içe aktarılır
(asama 3, kuyruk ∈ k5-test-v2…v5, rc=0, varyant '-test' ile biter).
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
WS = HERE.parents[1]
RUNS = WS / "runs"
SON = WS / "sonuclar"
DATA = WS / "data"
sys.path.insert(0, str(WS / "varyantlar" / "K5_test"))
import k5_analiz as k5a  # noqa: E402  (yalnız fonksiyonlar; main() __main__ korumalı)

SETLER = ["sst2", "cr", "trec", "agnews"]
SET_AD = {"sst2": "SST-2", "cr": "CR", "trec": "TREC-6", "agnews": "AG News"}
TREC_KISA = ["DESC", "ENTY", "ABBR", "HUM", "NUM", "LOC"]   # labels.json sırası: description, entities, abbreviation, human, numeric, location


def jl(p):
    with open(p, encoding="utf-8") as f:
        return [json.loads(x) for x in f if x.strip()]


def jread(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def sinif_adlari(st):
    lab = jread(DATA / st / "labels.json")
    ad = [lab[str(i)] for i in range(len(lab))]
    return TREC_KISA if st == "trec" else ad


def gecerli():
    G, dislanan = k5a.gecerli_test_kosumlari()
    return G, dislanan


def preds(d, st):
    R = jl(Path(d) / f"preds_test_{st}.jsonl")
    R.sort(key=lambda r: r["test_index"])
    return R


def alt1000():
    return k5a.alt1000_idx()


def kollar(G):
    """Kol adı → [(koşum dizini, tahmin alanı, metrics öneki)]. Çok birimli kollar (5 seed / 5 alt küme) ortalanır."""
    K = {
        "SF-8": [(G[("baseline_setfit-test", k)], "pred", "test_") for k in range(5)],
        "H03": [(G[("H03_sifir_etiket_pl8-test", k)], "pred", "test_") for k in range(5)],
        "H01_kal": [(G[("H01_llm_kalib_u400-test", k)], "pred", "test_") for k in range(5)],
        "v1_ham": [(G[("baseline_llm0-test", 0)], "pred", "test_")],
        "v1_kal": [(G[("baseline_llm0-test", 0)], "pred_kal", "kal_test_")],
    }
    for v in ["v2", "v3", "v4", "v5"]:
        d = G[(f"H05_prompt_{v}-test", 0)]
        K[f"{v}_ham"] = [(d, "pred", "test_")]
        K[f"{v}_kal"] = [(d, "pred_kal", "kal_test_")]
    return K


def kirp(t, n=200):
    t = " ".join(str(t).split())
    return t if len(t) <= n else t[: n - 1].rstrip() + "…"
