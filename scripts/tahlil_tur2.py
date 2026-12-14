# -*- coding: utf-8 -*-
"""tahlil_tur2.py — K4 tur 2 tahlili için bağımsız son-işlem (model çağrısı YOK, test AÇILMAZ).
H05: 5 şablon × 4 set ham/kalibre (U0[:100] log-ortalama ofset), mekanizma (etiket kütlesi, çoğunluk oranı/sınıfı,
TV, ECE, merkezlenmiş önsel U100 ve içerik-serbest, sınıf recall), SF−LLM farkı + örnek-bootstrap %95 GA.
H04 keşifsel: aynı q=0.10 SF-güven kuralı, LLM bileşeni = şablon p'nin U0[:100]-kalibre tahmini (5 seed; LEADERBOARD DIŞI).
Çıktı: sonuclar/tahlil-tur2-veri.json + stdout özet.
Kullanım: $PY scripts/tahlil_tur2.py
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "varyantlar" / "llm_onbellek"))
import ortak_onbellek as oo  # noqa: E402
from ortak_onbellek import ortak  # noqa: E402
import numpy as np  # noqa: E402

WS = ortak.WS
SETLER = ortak.SETLER
SABLON = ["v1", "v2", "v3", "v4", "v5"]
B = 2000  # bootstrap
U0 = oo.u_alt_kume(0)[:100]


def sablon_oku(p, st):
    """→ S_val (N×K, val sırasında), S_u100 (100×K), S_cf (3×K)"""
    if p == "v1":
        d = oo.ONBELLEK_KALICI
        S, iv = oo.onbellek_oku(d, st, "val")
        Su, iu = oo.onbellek_oku(d, st, "u2000")
        pos = {int(u): j for j, u in enumerate(iu)}
        Su = Su[[pos[u] for u in U0]]
        Scf, _ = oo.onbellek_oku(d, st, "icerikserbest")
    else:
        d = WS / "onbellek" / f"llm0_p{p[1]}"
        S, iv = oo.onbellek_oku(d, st, "val")
        Su, iu = oo.onbellek_oku(d, st, "u100")
        assert [int(x) for x in iu] == U0, f"{p}/{st}: u100 indeksleri U0[:100] değil"
        Scf, _ = oo.onbellek_oku(d, st, "icerikserbest")
    iv = [int(x) for x in iv]
    o = np.argsort(iv)
    assert sorted(iv) == list(range(len(iv))), f"{p}/{st}: val indeksleri tam değil"
    return S[o], Su, Scf


def main():
    gold, sf_pred, sf_conf, sf_dogru = {}, {}, {}, {}
    for st in SETLER:
        rows = ortak.jsonl_oku(ortak.DATA / st / "val.jsonl")
        gold[st] = np.array([int(r["label"]) for r in rows])
        sf_pred[st], sf_conf[st] = [], []
        for k in range(5):
            pr = ortak.jsonl_oku(WS / "runs" / oo.EBEVEYN_SF[k] / f"preds_{st}.jsonl")
            assert all(pr[i]["text"] == rows[i]["text"] for i in range(len(rows)))
            sf_pred[st].append(np.array([int(r["pred"]) for r in pr]))
            sf_conf[st].append(np.array([max(float(x) for x in r["skorlar"]) for r in pr]))
        sf_dogru[st] = np.mean([(sf_pred[st][k] == gold[st]) for k in range(5)], axis=0)  # örnek başı 5-seed ort doğruluk
    out = {"sablon": {}, "sf": {st: float(sf_dogru[st].mean()) for st in SETLER}}
    out["sf"]["ort"] = float(np.mean([out["sf"][s] for s in SETLER]))
    dogru = {}
    for p in SABLON:
        R = {}
        for st in SETLER:
            ad = ortak.etiketler(st); K = len(ad)
            S, Su, Scf = sablon_oku(p, st)
            g = gold[st]
            b = Su.mean(0); bc = Scf.mean(0)
            ph, pk = S.argmax(1), (S - b).argmax(1)
            Ph, Pk = oo.softmax_satir(S), oo.softmax_satir(S - b)
            dogru[(p, st, "ham")] = (ph == g).astype(float); dogru[(p, st, "kal")] = (pk == g).astype(float)
            say_h = np.bincount(ph, minlength=K) / len(g); say_k = np.bincount(pk, minlength=K) / len(g)
            uh = Su.argmax(1)
            R[st] = {
                "ham": float((ph == g).mean()), "kal": float((pk == g).mean()),
                "kutle_val": float(np.exp(S).sum(1).mean()), "kutle_u": float(np.exp(Su).sum(1).mean()),
                "cog_ham": float(say_h.max()), "cog_sinif_ham": ad[int(say_h.argmax())],
                "cog_kal": float(say_k.max()), "cog_sinif_kal": ad[int(say_k.argmax())],
                "tahmin_orani_ham": {ad[c]: round(float(say_h[c]), 3) for c in range(K)},
                "tv_ham": oo.tv_mesafe(list(ph), list(g), K), "tv_kal": oo.tv_mesafe(list(pk), list(g), K),
                "ece_ham": oo.ece10(Ph, g), "ece_kal": oo.ece10(Pk, g),
                "onsel_u100_merkez": {ad[c]: round(float(b[c] - b.mean()), 2) for c in range(K)},
                "onsel_cf_merkez": {ad[c]: round(float(bc[c] - bc.mean()), 2) for c in range(K)},
                "u100_argmax_cog": float(np.bincount(uh, minlength=K).max() / len(uh)),
                "u100_argmax_cog_sinif": ad[int(np.bincount(uh, minlength=K).argmax())],
                "recall_ham": {ad[c]: round(float((ph[g == c] == c).mean()), 3) for c in range(K) if (g == c).any()},
                "recall_kal": {ad[c]: round(float((pk[g == c] == c).mean()), 3) for c in range(K) if (g == c).any()},
                "pred_kal": pk.tolist(), "pred_ham": ph.tolist(),
            }
        for kk in ("ham", "kal"):
            R[f"{kk}_ort"] = float(np.mean([R[s][kk] for s in SETLER]))
        out["sablon"][p] = R
    # SF − LLM farkı ve örnek-bootstrap %95 GA (set içinde örnek yeniden örnekleme; ort = 4 set ortalaması)
    rng = np.random.RandomState(7)
    idx = {st: [rng.randint(0, len(gold[st]), len(gold[st])) for _ in range(B)] for st in SETLER}
    fark = {}
    for p in SABLON:
        for kk in ("ham", "kal"):
            d_set = {}
            boot = np.zeros(B)
            for st in SETLER:
                dd = sf_dogru[st] - dogru[(p, st, kk)]
                bs = np.array([dd[ix].mean() for ix in idx[st]])
                d_set[st] = (float(dd.mean()), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5)))
                boot += bs / len(SETLER)
            dort = float(np.mean([d_set[s][0] for s in SETLER]))
            fark[f"{p}_{kk}"] = {"set": d_set, "ort": (dort, float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5)))}
    # 5-şablon ortalaması (dağılımın merkezi) için de
    for kk in ("ham", "kal"):
        boot = np.zeros(B); d_set = {}
        for st in SETLER:
            dd = sf_dogru[st] - np.mean([dogru[(p, st, kk)] for p in SABLON], axis=0)
            bs = np.array([dd[ix].mean() for ix in idx[st]])
            d_set[st] = (float(dd.mean()), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5)))
            boot += bs / len(SETLER)
        fark[f"sablon_ort_{kk}"] = {"set": d_set, "ort": (float(np.mean([d_set[s][0] for s in SETLER])),
                                                         float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5)))}
    out["sf_eksi_llm"] = fark
    # H04 keşifsel: q=0.10, devir SF_k güveninden; LLM = şablon p kalibre (U0[:100], k'dan bağımsız)
    rt = {}
    for p in SABLON:
        for kk in ("kal", "ham"):
            per_k, orc_k, isabet = [], [], {"yararli": 0, "zararli": 0}
            for k in range(5):
                accs, orcs = [], []
                for st in SETLER:
                    N = len(gold[st]); n = int(math.floor(0.10 * N + 1e-9))
                    conf = sf_conf[st][k]
                    sira = sorted(range(N), key=lambda i: (conf[i], i))
                    D = np.zeros(N, dtype=bool); D[sira[:n]] = True
                    pl = np.array(out["sablon"][p][st][f"pred_{kk}"])
                    ps = sf_pred[st][k]
                    pr = np.where(D, pl, ps)
                    accs.append(float((pr == gold[st]).mean()))
                    orcs.append(float(((ps == gold[st]) | (pl == gold[st])).mean()))
                    isabet["yararli"] += int(((ps != gold[st]) & (pl == gold[st]) & D).sum())
                    isabet["zararli"] += int(((ps == gold[st]) & (pl != gold[st]) & D).sum())
                per_k.append(float(np.mean(accs))); orc_k.append(float(np.mean(orcs)))
            sf_k = [float(np.mean([(sf_pred[s][k] == gold[s]).mean() for s in SETLER])) for k in range(5)]
            dk = [100 * (a - b) for a, b in zip(per_k, sf_k)]
            rt[f"{p}_{kk}"] = {"ort": float(np.mean(per_k)), "delta_k": [round(x, 2) for x in dk],
                               "delta_ort": float(np.mean(dk)), "n_pozitif": sum(1 for x in dk if x > 0),
                               "oracle_ort": float(np.mean(orc_k)), "isabet": isabet["yararli"] / max(1, isabet["yararli"] + isabet["zararli"])}
    out["router_kesifsel"] = rt
    for p in SABLON:
        for st in SETLER:
            out["sablon"][p][st].pop("pred_kal"); out["sablon"][p][st].pop("pred_ham")
    hedef = WS / "sonuclar" / "tahlil-tur2-veri.json"
    hedef.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    # özet
    print("SF", {s: round(out["sf"][s], 4) for s in SETLER}, round(out["sf"]["ort"], 4))
    for p in SABLON:
        R = out["sablon"][p]
        print(f"\n== {p}: ham {R['ham_ort']:.4f} kal {R['kal_ort']:.4f}")
        for st in SETLER:
            r = R[st]
            print(f"  {st}: ham {r['ham']:.3f} kal {r['kal']:.3f} kütle {r['kutle_val']:.3f} çoğ_ham {r['cog_ham']:.3f}({r['cog_sinif_ham']}) "
                  f"çoğ_kal {r['cog_kal']:.3f}({r['cog_sinif_kal']}) TV {r['tv_ham']:.3f}/{r['tv_kal']:.3f} ECE {r['ece_ham']:.3f}/{r['ece_kal']:.3f} "
                  f"U100argmaxçoğ {r['u100_argmax_cog']:.2f}({r['u100_argmax_cog_sinif']})")
            print(f"     önsel U100 {r['onsel_u100_merkez']}  cf {r['onsel_cf_merkez']}")
            print(f"     recall ham {r['recall_ham']}  kal {r['recall_kal']}")
    print("\nSF − LLM (puan, %95 GA):")
    for key, v in fark.items():
        o = v["ort"]
        print(f"  {key}: ort {100*o[0]:+.2f} [{100*o[1]:+.2f}, {100*o[2]:+.2f}] | " +
              " ".join(f"{s} {100*v['set'][s][0]:+.1f}[{100*v['set'][s][1]:+.1f},{100*v['set'][s][2]:+.1f}]" for s in SETLER))
    print("\nRouter keşifsel (q=0.10):")
    for key, v in rt.items():
        print(f"  {key}: ort {v['ort']:.4f} Δ {v['delta_ort']:+.2f} ({v['n_pozitif']}/5 >0) Δk {v['delta_k']} oracle {v['oracle_ort']:.4f} isabet {v['isabet']:.3f}")


if __name__ == "__main__":
    main()
