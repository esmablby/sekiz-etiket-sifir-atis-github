# -*- coding: utf-8 -*-
"""sf_test_kos.py — K5 test: baseline_setfit-test (--mod setfit) ve H03_sifir_etiket_pl8-test (--mod sifir_etiket).

Eğitim/val kodu KOPYALANMAZ: scripts/rakip_kos.main() (setfit) ya da varyantlar/H02_hibrit_pl/hibrit_kos.main()
(sifir_etiket) olduğu gibi --split val ile çağrılır. Yalnız iki kanca takılır (eğitimi/RNG'yi etkilemez):
  1. setfit.SetFitModel.from_pretrained → oluşturulan modeli yakalar.
  2. ortak.preds_yaz → orijinali çağırır (val preds), sonra AYNI modelle etiketsiz test metinleri üzerinde
     predict_proba (batch 64) yapar, modeli %LOCALAPPDATA%/dz/1-9/ckpt/... altına kaydeder ve yeniden yükleyip
     16 test örneğinde olasılık eşitliğini doğrular. Her set döngüsünün başında rakip kodu RNG'yi yeniden tohumlar;
     test çıkarımı bir sonraki setin eğitimini etkilemez.
Sonra (eğitim bittikten sonra):
  * VAL YENİDEN-ÜRETİM denetimi: val preds ↔ ebeveyn aşama-3 koşumunun preds'i (metin eşlemeli): valrep_uyum_<set>,
    valrep_uyum_min, valrep_maxdp_<set>, valrep_acc_fark_<set>; valrep_tekrarlanamadi = 1 (uyum_min < 0.99) bayrağı.
  * --test-etiket 1 (YALNIZ aşama 3): test.jsonl açılır, test_acc_<set>, test_f1macro_<set>, test_acc_ort, ... yazılır.
    --test-etiket 0 (aşama 1–2): test.jsonl AÇILMAZ; yalnız etiketsiz denetimler (testmetin_*).

Kullanım:
  $PY varyantlar/K5_test/sf_test_kos.py --mod setfit --seed k --varyant baseline_setfit-test --test-etiket 1 --out {RUN_DIR}
      [--setler sst2] [--test-limit 20] [--ckpt-alt duman]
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

H03_EBEVEYN = {0: "20261018-174818_H03_sifir_etiket_pl8_s0", 1: "20261018-180934_H03_sifir_etiket_pl8_s1",
               2: "20261018-183136_H03_sifir_etiket_pl8_s2", 3: "20261018-185218_H03_sifir_etiket_pl8_s3",
               4: "20261018-191154_H03_sifir_etiket_pl8_s4"}   # tur1 aşama 3


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mod", required=True, choices=["setfit", "sifir_etiket"])
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--varyant", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--setler", default=",".join(ortak.SETLER))
    ap.add_argument("--test-etiket", type=int, choices=[0, 1], required=True)
    ap.add_argument("--test-limit", type=int, default=0, help="aşama 1–2: set başına etiketsiz test örneklemi")
    ap.add_argument("--ckpt-alt", default=None, help="ckpt alt dizini (varsayılan <varyant>; duman için 'duman')")
    ap.add_argument("--ckpt-kaydet", type=int, choices=[0, 1], default=1)
    a = ap.parse_args()
    if a.test_etiket:
        ortak.test_kilidi("test", a.varyant)               # '-test' sonekli varyant şart
        if a.test_limit:
            raise SystemExit("HATA: --test-etiket 1 yalnız tam testte (limit yok)")
    rd = ortak.run_dir(a.out)
    setler = [s.strip() for s in a.setler.split(",") if s.strip()]
    ckpt_dir = k5.CKPT_KOK / (a.ckpt_alt or a.varyant) / f"s{a.seed}"

    import numpy as np
    import setfit
    orig_fp = setfit.SetFitModel.from_pretrained
    YAK = {}

    def yakala(*args, **kw):
        mdl = orig_fp(*args, **kw)
        YAK["model"] = mdl
        return mdl
    setfit.SetFitModel.from_pretrained = yakala

    TEST = {}
    orig_py = ortak.preds_yaz

    def preds_yaz_kanca(rd_, st, texts, gold, pred, skorlar, ad):
        orig_py(rd_, st, texts, gold, pred, skorlar, ad)
        mdl = YAK["model"]
        # yakalanan model değerlendirilen modelle aynı mı? (ilk 8 val örneği)
        pv = np.asarray(mdl.predict_proba(texts[:8], batch_size=64, as_numpy=True, show_progress_bar=False))
        cls = [int(c) for c in getattr(mdl.model_head, "classes_", range(len(ad)))]
        full_v = np.zeros((len(pv), len(ad)))
        for j, c in enumerate(cls):
            full_v[:, c] = pv[:, j]
        kanca_fark = float(np.abs(full_v - np.asarray(skorlar)[:8]).max())
        assert kanca_fark < 1e-5, f"{st}: yakalanan model değerlendirilen modelle aynı değil ({kanca_fark})"
        idx = k5.test_secimi(st, False, a.test_limit)
        tum = k5.test_metin_oku(st)
        tx = [tum[i] for i in idx]
        t1 = time.time()
        pr = np.asarray(mdl.predict_proba(tx, batch_size=64, as_numpy=True, show_progress_bar=False))
        t_ci = time.time() - t1
        full = np.zeros((len(tx), len(ad)))
        for j, c in enumerate(cls):
            full[:, c] = pr[:, j]
        pt = [int(cls[i]) for i in pr.argmax(1)]
        kayit = {"ckpt": None, "ckpt_yeniden_yukleme_maxdp": None}
        if a.ckpt_kaydet:
            yol = ckpt_dir / st
            yol.mkdir(parents=True, exist_ok=True)
            mdl.save_pretrained(str(yol))
            m2 = orig_fp(str(yol))
            p2 = np.asarray(m2.predict_proba(tx[:16], batch_size=64, as_numpy=True, show_progress_bar=False))
            kayit = {"ckpt": str(yol), "ckpt_yeniden_yukleme_maxdp": float(np.abs(p2 - pr[:16]).max())}
            del m2
        TEST[st] = {"idx": idx, "tx": tx, "prob": full, "pred": pt, "t_ci": t_ci, "kanca_fark": kanca_fark,
                    "cls": cls, **kayit}
        ortak.progress(rd, adim=0, set=st, asama="test_cikarim_bitti", n=len(tx))
        print(f"[k5-sf] {st}: test çıkarımı n={len(tx)} {1000 * t_ci / max(1, len(tx)):.1f} ms/örnek "
              f"kanca_fark={kanca_fark:.1e} ckpt={kayit['ckpt']} yeniden_yükleme_maxdp={kayit['ckpt_yeniden_yukleme_maxdp']}")
    ortak.preds_yaz = preds_yaz_kanca

    # ---- eğitim + val: rakip/H03 kodu DEĞİŞTİRİLMEDEN ----
    if a.mod == "setfit":
        import rakip_kos as govde  # noqa: F401  (scripts/ ortak_onbellek tarafından sys.path'te)
        ebeveyn = oo.EBEVEYN_SF[a.seed]
        argv = ["--seed", str(a.seed), "--setler", ",".join(setler), "--split", "val", "--varyant", a.varyant, "--out", str(rd)]
    else:
        sys.path.insert(0, str(k5.VAR / "H02_hibrit_pl"))
        import hibrit_kos as govde  # noqa: F401
        ebeveyn = H03_EBEVEYN[a.seed]
        argv = ["--mod", "sifir_etiket", "--seed", str(a.seed), "--setler", ",".join(setler), "--split", "val",
                "--varyant", a.varyant, "--out", str(rd)]
    sys.argv = [sys.argv[0]] + argv
    t0 = time.time()
    govde.main()
    t_govde = time.time() - t0
    m = json.loads((rd / "metrics.json").read_text(encoding="utf-8"))
    assert set(TEST) == set(setler), f"test çıkarımı eksik: {set(setler) - set(TEST)}"

    # ---- VAL YENİDEN-ÜRETİM ----
    eb = ortak.WS / "runs" / ebeveyn
    em = json.loads((eb / "metrics.json").read_text(encoding="utf-8"))
    uy = []
    for st in setler:
        A = ortak.jsonl_oku(rd / f"preds_{st}.jsonl")
        B = {r["text"]: r for r in ortak.jsonl_oku(eb / f"preds_{st}.jsonl")}
        ortak_ = [r for r in A if r["text"] in B]
        assert len(ortak_) == len(A), f"{st}: val örnekleri ebeveynde yok"
        u = sum(1 for r in ortak_ if r["pred"] == B[r["text"]]["pred"]) / len(ortak_)
        dp = max(abs(p - q) for r in ortak_ for p, q in zip(r["skorlar"], B[r["text"]]["skorlar"]))
        m[f"valrep_uyum_{st}"] = u
        m[f"valrep_maxdp_{st}"] = float(dp)
        m[f"valrep_acc_fark_{st}"] = m[f"val_acc_{st}"] - em[f"val_acc_{st}"]
        m[f"valrep_n_{st}"] = len(ortak_)
        uy.append(u)
    m["valrep_uyum_min"] = min(uy)
    m["valrep_tekrarlanamadi"] = int(min(uy) < 0.99)
    m["valrep_ebeveyn_run"] = ebeveyn
    m["k5_kanca_maxfark"] = max(TEST[s]["kanca_fark"] for s in setler)
    m["denetim_etiketli_testjsonl_erisim_tahmin_sonu"] = ERISIM.test_sayisi()     # tahminler bitti: 0 olmalı

    # ---- etiketsiz test denetimleri (her aşama) ----
    t_test = 0.0
    for st in setler:
        T = TEST[st]; K = len(ortak.etiketler(st))
        m[f"testmetin_n_{st}"] = len(T["idx"])
        m[f"testmetin_cogunluk_orani_{st}"] = k5.cogunluk(T["pred"], K)
        m[f"testmetin_proba_sonlu_{st}"] = int(k5.sonlu_mu(T["prob"]))
        m[f"testmetin_ornek_basina_ms_{st}"] = round(1000 * T["t_ci"] / max(1, len(T["idx"])), 3)
        if T["ckpt_yeniden_yukleme_maxdp"] is not None:
            m[f"ckpt_yeniden_yukleme_maxdp_{st}"] = T["ckpt_yeniden_yukleme_maxdp"]
            m[f"ckpt_{st}"] = T["ckpt"]
        t_test += T["t_ci"]
    if any(T["ckpt_yeniden_yukleme_maxdp"] is not None for T in TEST.values()):
        m["ckpt_yeniden_yukleme_maxdp"] = max(T["ckpt_yeniden_yukleme_maxdp"] for T in TEST.values()
                                              if T["ckpt_yeniden_yukleme_maxdp"] is not None)
    m["testmetin_cikarim_sure_sn"] = round(t_test, 2)
    m["govde_sure_sn"] = round(t_govde, 2)

    # ---- TEST ETİKETİ (yalnız aşama 3) ----
    alt = k5.alt1000() if "agnews" in setler else None
    for st in setler:
        T = TEST[st]; ad = ortak.etiketler(st); K = len(ad)
        satir = [{"pred": T["pred"][j], "pred_ad": ad[T["pred"][j]],
                  "skorlar": [round(float(x), 6) for x in T["prob"][j]]} for j in range(len(T["idx"]))]
        gold = None
        if a.test_etiket:
            gold = k5.test_etiket_oku(st, T["idx"], T["tx"])
            sinif = k5.test_metrikleri(m, "test_", st, gold, T["pred"], T["prob"], K,
                                       alt_idx=(alt if st == "agnews" else None), idx=T["idx"])
            m[f"n_test_{st}"] = len(gold)
            for c, x in enumerate(sinif):
                if x == x:
                    m.setdefault("alt_grup_test", {})[f"{st}_{ad[c]}"] = x
            for j in range(len(satir)):
                satir[j]["gold_ad"] = ad[gold[j]]
            print(f"[k5-sf] {st}: test_acc={m[f'test_acc_{st}']:.4f} f1m={m[f'test_f1macro_{st}']:.4f} "
                  f"(val {m[f'val_acc_{st}']:.4f}) n={len(gold)}")
        k5.preds_test_yaz(rd, st, T["idx"], T["tx"], gold, satir)
    if a.test_etiket:
        k5.ortalamalar(m, "test_", setler)
        m["val_test_dusus_ort"] = m["val_acc_ort"] - m["test_acc_ort"]
    m["k5_etiket_okundu"] = int(bool(a.test_etiket))
    m["denetim_etiketli_testjsonl_erisim"] = ERISIM.test_sayisi()
    m["k5_varyant"] = a.varyant
    m["k5_mod"] = a.mod
    k5.kol_kopya(m, "sf" if a.mod == "setfit" else "h03")
    ortak.atomik_json(rd / "dosya_erisim_k5.json", {"acilan_data_dosyalari": ERISIM.acilan})
    ortak.atomik_json(rd / "metrics.json", m)
    print(f"[k5-sf] {a.varyant} s{a.seed}: val_acc_ort={m['val_acc_ort']:.4f} valrep_uyum_min={m['valrep_uyum_min']:.4f} "
          f"tekrarlanamadi={m['valrep_tekrarlanamadi']} test_etiket={a.test_etiket} "
          f"test.jsonl erişim={m['denetim_etiketli_testjsonl_erisim']}"
          + (f" test_acc_ort={m['test_acc_ort']:.4f}" if a.test_etiket else ""))


if __name__ == "__main__":
    main()
