# -*- coding: utf-8 -*-
"""pseudo_denetim.py — P_k sahte etiket SAFLIĞI (gold'a göre). YALNIZ ANALİZ: seçime/eğitime geri besleme yok.
Gold dosyasını açan TEK betik budur (pseudo_sec.py ve hibrit_kos.py açmaz). hibrit_kos.py eğitim+değerlendirme
bittikten SONRA bunu ayrı süreç olarak çağırır ve çıktıyı metrics'e 'pseudo_dogruluk_*' olarak kopyalar.

Kullanım: $PY pseudo_denetim.py --pseudo <jsonl> [--pseudo ...] --out <json>
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "llm_onbellek"))
import ortak_onbellek as oo  # noqa: E402
from ortak_onbellek import ortak  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pseudo", action="append", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    sonuc = {}
    for p in a.pseudo:
        p = Path(p)
        st = p.parent.name
        rows = ortak.jsonl_oku(p)
        gold = ortak.jsonl_oku(ortak.DATA / st / "unlabeled_2000_gold.jsonl")
        u = ortak.jsonl_oku(ortak.DATA / st / "unlabeled_2000.jsonl")
        assert len(gold) == len(u) and all(gold[i]["text"] == u[i]["text"] for i in range(0, len(u), 97))
        ad = ortak.etiketler(st)
        dogru = [int(gold[r["u_index"]]["label"]) == int(r["label"]) for r in rows]
        d = {"n": len(rows), "dogruluk": sum(dogru) / max(1, len(rows))}
        for c in range(len(ad)):
            ix = [j for j, r in enumerate(rows) if int(r["label"]) == c]
            d[f"sinif_{c}"] = (sum(dogru[j] for j in ix) / len(ix)) if ix else None
        sonuc[st] = d
        print(f"[denetim] {p.name} ({st}): saflık {d['dogruluk']:.3f} n={len(rows)}")
    ortak.atomik_json(Path(a.out), sonuc)


if __name__ == "__main__":
    main()
