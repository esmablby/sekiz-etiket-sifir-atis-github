# -*- coding: utf-8 -*-
"""h01_test.py — K5 test: H01_llm_kalib_u400-test (alt küme k ∈ 0..4). Model çağrısı YOK; son-işlem.

Ham log-prob test önbelleği (baseline_llm0-test koşumunun yazdığı --onbellek-test, varsayılan onbellek/llm0_test) üzerinde
H01 karar kuralı: argmax_c [s_c(x) − b_c], b_c = ortalama_{u∈U_k} s_c(u), U_k = RandomState(1234).permutation(2000) blok k
(400) — val aşamasındaki varyantlar/H01_llm_kalib/kalibre.py ile aynı önsel (aynı sırada log-ortalama), onbellek/llm0 u2000.
VAL YENİDEN-ÜRETİM: aynı önselle val önbelleğinden kalibre tahmin → H01 aşama-3 koşumunun (tur1) preds'iyle argmax uyumu.
--test-etiket 1 (yalnız aşama 3): test.jsonl açılır; test_acc_<set> = KALİBRE (H01), test_acc_ham_<set> = ham (ebeveyn).

Kullanım:
  $PY varyantlar/K5_test/h01_test.py --alt-kume k --seed k --varyant H01_llm_kalib_u400-test --onbellek-test onbellek/llm0_test
      --test-etiket 1 --out {RUN_DIR}
"""
import argparse
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import k5_ortak as k5  # noqa: E402
from k5_ortak import oo, ortak  # noqa: E402

ortak.ortam_varsayilanlari()
ERISIM = oo.DosyaErisimGunlugu()

H01_EBEVEYN = {0: "20261018-135915_H01_llm_kalib_u400_s0", 1: "20261018-135916_H01_llm_kalib_u400_s1",
               2: "20261018-135916_H01_llm_kalib_u400_s2", 3: "20261018-135917_H01_llm_kalib_u400_s3",
               4: "20261018-135917_H01_llm_kalib_u400_s4"}   # tur1 aşama 3


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--alt-kume", type=int, required=True)
    ap.add_argument("--seed", type=int, default=None)
    ap.add_argument("--varyant", required=True)
    ap.add_argument("--onbellek-test", required=True)
    ap.add_argument("--onbellek-val", default=str(oo.ONBELLEK_KALICI))
    ap.add_argument("--test-etiket", type=int, choices=[0, 1], required=True)
    ap.add_argument("--setler", default=",".join(ortak.SETLER))
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    if a.seed is not None and a.seed != a.alt_kume:
        raise SystemExit("HATA: --seed ile --alt-kume farklı")
    if a.test_etiket:
        ortak.test_kilidi("test", a.varyant)
    k = a.alt_kume
    rd = ortak.run_dir(a.out)
    setler = [s.strip() for s in a.setler.split(",") if s.strip()]
    obv = Path(a.onbellek_val)
    obt = Path(a.onbellek_test) if Path(a.onbellek_test).is_absolute() else ortak.WS / a.onbellek_test
    import numpy as np
    t0 = time.time()
    m, T = {}, {}
    eb = ortak.WS / "runs" / H01_EBEVEYN[k]
    uy = []
    for st in setler:
        man = oo.manifest_oku(obv, st)
        for fn, h in man["dosya_sha256"].items():
            assert oo.sha256_dosya(obv / fn) == h, f"{st}: val önbelleği değişmiş: {fn}"
        ad = man["etiketler"]; K = len(ad)
        Su, iu = oo.onbellek_oku(obv, st, "u2000")
        upos = {int(u): j for j, u in enumerate(iu)}
        uk_satir = [upos[u] for u in oo.u_alt_kume(k) if u in upos]
        b = Su[uk_satir].mean(0)                                     # kalibre.py ile aynı sıra ve işlem
        # --- val yeniden-üretim ---
        Sv, iv = oo.onbellek_oku(obv, st, "val")
        predv = [int(x) for x in (Sv - b).argmax(1)]
        ep = ortak.jsonl_oku(eb / f"preds_{st}.jsonl")
        epd = {int(r["val_index"]): int(r["pred"]) for r in ep}
        u = sum(1 for j, i in enumerate(iv) if epd[int(i)] == predv[j]) / len(iv)
        uy.append(u)
        val_rows = ortak.jsonl_oku(ortak.DATA / st / "val.jsonl")
        gv = [int(val_rows[int(i)]["label"]) for i in iv]
        m[f"valrep_uyum_{st}"] = u
        m[f"val_acc_{st}"] = ortak.metrikler(gv, predv, K)[0]
        m[f"kalib_onsel_n_{st}"] = len(uk_satir)
        for c in range(K):
            m[f"kalib_onsel_{st}_{c}"] = float(b[c])
        # --- test (etiketsiz) ---
        tman = json.loads((obt / f"onbellek_{st}_test.json").read_text(encoding="utf-8"))
        lp_yol, ix_yol = oo.onbellek_yol(obt, st, "test")
        assert oo.sha256_dosya(lp_yol) == tman["dosya_sha256"][lp_yol.name], f"{st}: test önbelleği değişmiş"
        assert tman["imza"]["prompt_sha256"] == man["imza"]["prompt_sha256"], f"{st}: test önbelleği v1 değil"
        S = np.load(lp_yol); idx = [int(x) for x in np.load(ix_yol)]
        tum = k5.test_metin_oku(st)
        tx = [tum[i] for i in idx]
        Sk = S - b
        pred = [int(x) for x in Sk.argmax(1)]; pred_h = [int(x) for x in S.argmax(1)]
        m[f"testmetin_n_{st}"] = len(idx)
        m[f"testmetin_cogunluk_orani_{st}"] = k5.cogunluk(pred, K)
        m[f"testmetin_logp_sonlu_{st}"] = int(k5.sonlu_mu(S))
        m[f"testmetin_kume_{st}"] = "tam" if not tman.get("test_limit") else f"limit{tman['test_limit']}"
        T[st] = dict(idx=idx, tx=tx, S=S, Sk=Sk, pred=pred, pred_h=pred_h, ad=ad,
                     prob=oo.softmax_satir(Sk), prob_h=oo.softmax_satir(S))
    m["valrep_uyum_min"] = min(uy)
    m["valrep_tekrarlanamadi"] = int(min(uy) < 1.0)
    m["valrep_ebeveyn_run"] = H01_EBEVEYN[k]
    m["val_acc_ort"] = sum(m[f"val_acc_{s}"] for s in setler) / len(setler)
    m["denetim_etiketli_testjsonl_erisim_tahmin_sonu"] = ERISIM.test_sayisi()
    alt = k5.alt1000() if "agnews" in setler else None
    for st in setler:
        D = T[st]; ad = D["ad"]; K = len(ad)
        satir = [{"pred": D["pred"][j], "pred_ham": D["pred_h"][j],
                  "skorlar": [round(float(x), 6) for x in D["prob"][j]],
                  "skorlar_ham": [round(float(x), 6) for x in D["prob_h"][j]]} for j in range(len(D["idx"]))]
        gold = None
        if a.test_etiket:
            gold = k5.test_etiket_oku(st, D["idx"], D["tx"])
            k5.test_metrikleri(m, "test_", st, gold, D["pred"], D["prob"], K,
                               alt_idx=(alt if st == "agnews" else None), idx=D["idx"])
            k5.test_metrikleri(m, "test_ham_", st, gold, D["pred_h"], D["prob_h"], K,
                               alt_idx=(alt if st == "agnews" else None), idx=D["idx"])
            m[f"h01_test_delta_{st}"] = m[f"test_acc_{st}"] - m[f"test_ham_acc_{st}"]
            m[f"n_test_{st}"] = len(gold)
            for j in range(len(satir)):
                satir[j]["gold_ad"] = ad[gold[j]]
            print(f"[k5-h01 k={k}] {st}: test ham {m[f'test_ham_acc_{st}']:.4f} → kal {m[f'test_acc_{st}']:.4f}")
        k5.preds_test_yaz(rd, st, D["idx"], D["tx"], gold, satir)
    if a.test_etiket:
        k5.ortalamalar(m, "test_", setler)
        k5.ortalamalar(m, "test_ham_", setler)
        m["h01_test_delta_ort"] = m["test_acc_ort"] - m["test_ham_acc_ort"]
        m["val_test_dusus_ort"] = m["val_acc_ort"] - m["test_acc_ort"]
    m["k5_etiket_okundu"] = int(bool(a.test_etiket))
    m["denetim_etiketli_testjsonl_erisim"] = ERISIM.test_sayisi()
    m["alt_kume"] = k
    m["seed"] = k
    m["egitim_sure_sn"] = 0.0
    m["son_islem_sure_sn"] = round(time.time() - t0, 2)
    m["param_sayisi"] = 1543714304
    m["cihaz"] = ortak.CIHAZ
    m["onbellek_test_dizin"] = str(obt)
    m["k5_varyant"] = a.varyant
    k5.kol_kopya(m, "h01")
    ortak.atomik_json(rd / "dosya_erisim_k5.json", {"acilan_data_dosyalari": ERISIM.acilan})
    ortak.atomik_json(rd / "metrics.json", m)
    print(f"[k5-h01 k={k}] val_acc_ort={m['val_acc_ort']:.4f} valrep_uyum_min={m['valrep_uyum_min']:.4f} "
          f"test.jsonl erişim={m['denetim_etiketli_testjsonl_erisim']}"
          + (f" test_acc_ort={m['test_acc_ort']:.4f} (ham {m['test_ham_acc_ort']:.4f})" if a.test_etiket else ""))


if __name__ == "__main__":
    main()
