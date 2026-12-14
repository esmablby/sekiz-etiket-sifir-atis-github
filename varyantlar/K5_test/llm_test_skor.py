# -*- coding: utf-8 -*-
"""llm_test_skor.py — K5 test: baseline_llm0-test (prompt v1) ve H05_prompt_v{2..5}-test.

Puanlama yolu ALT-1 (varyantlar/llm_onbellek/llm_skor_onbellek.py) ile birebir: aynı MODEL/MODEL_REV, sohbet şablonu +
add_generation_prompt, uzunluğa göre sıralı sola dolgulu batch 8, açık position_ids, logits_to_keep=1, fp32, tam sözlük
log_softmax, 4 thread, çok-jetonlu etiketlerde toplam log-olasılık yedek yolu. puanla() orada da bir iç fonksiyon olduğundan
içe aktarılamaz → satır satır KOPYA; kopyanın doğruluğu her koşumda VAL YENİDEN-ÜRETİM denetimiyle kanıtlanır:
val'in tabakalı n'lik alt kümesi yeniden puanlanır ve val önbelleğiyle (onbellek/llm0 ya da llm0_p{k}, tam val, aşama-3)
karşılaştırılır → valrep_uyum_<set> (argmax; beklenen 1.0), valrep_maxdlogp_<set> (toplu-iş bileşimi farkı ~1e-5).
Mesaj kurucu: v1 → scripts/llm_zeroshot.mesajlar; v2–v5 → varyantlar/H05_prompt/prompt_skor.mesajlar (değiştirilmeden).

Test: etiketsiz data/<set>/test_metin.jsonl; AG ya tam (v1) ya da --ag-alt1000 (v2–v5). Ham log-prob test önbelleği
--onbellek-test altına yazılır (logp_<set>_test.npy, idx_<set>_test.npy, onbellek_<set>_test.json); --devam ile imzası
aynı set yeniden puanlanmaz. Kalibre = H01 tahmin edicisi (log-ortalama ofset) önsel U0[:100] (v1: onbellek/llm0 u2000
satırlarından; v_k: onbellek/llm0_p{k}/logp_<set>_u100.npy) — val aşamasındakiyle AYNI.
--test-etiket 1 (yalnız aşama 3): tahminler ve önbellek yazıldıktan SONRA test.jsonl açılır, metrikler hesaplanır.

Kullanım:
  $PY varyantlar/K5_test/llm_test_skor.py --prompt scripts/prompts/prompt_v1.json --sha <hex> --varyant baseline_llm0-test
      --onbellek-val onbellek/llm0 --onbellek-test onbellek/llm0_test --test-etiket 1 --val-denetim-n 100 --out {RUN_DIR}
      [--ag-alt1000] [--test-limit 25] [--setler sst2] [--devam]
"""
import argparse
import hashlib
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
import llm_zeroshot as lz  # noqa: E402
sys.path.insert(0, str(k5.VAR / "H05_prompt"))
import prompt_skor as ps  # noqa: E402  (yalnız mesajlar)


def kaydet_atomik(yol: Path, arr):
    import numpy as np
    import os
    tmp = yol.with_name(yol.name + ".tmp.npy")
    np.save(tmp, arr)
    os.replace(tmp, yol)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--prompt", required=True)
    ap.add_argument("--sha", required=True)
    ap.add_argument("--varyant", required=True)
    ap.add_argument("--kol", required=True, choices=["llm1", "p2", "p3", "p4", "p5"], help="kola özgü anahtar öneki")
    ap.add_argument("--onbellek-val", required=True)
    ap.add_argument("--onbellek-test", default=None, help="yoksa {RUN_DIR}/onbellek_test")
    ap.add_argument("--out", required=True)
    ap.add_argument("--setler", default=",".join(ortak.SETLER))
    ap.add_argument("--ag-alt1000", action="store_true")
    ap.add_argument("--test-limit", type=int, default=0)
    ap.add_argument("--test-etiket", type=int, choices=[0, 1], required=True)
    ap.add_argument("--val-denetim-n", type=int, default=100)
    ap.add_argument("--u-n", type=int, default=100)
    ap.add_argument("--devam", action="store_true")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--batch", type=int, default=8)
    ap.add_argument("--threads", type=int, default=4)
    a = ap.parse_args()
    if a.test_etiket:
        ortak.test_kilidi("test", a.varyant)
        if a.test_limit:
            raise SystemExit("HATA: --test-etiket 1 yalnız tam testte (limit yok)")
    rd = ortak.run_dir(a.out)
    setler = [s.strip() for s in a.setler.split(",") if s.strip()]
    ppath = Path(a.prompt)
    if not ppath.is_absolute():
        ppath = ortak.WS / ppath
    praw = ppath.read_bytes()
    psha = hashlib.sha256(praw).hexdigest()
    if psha != a.sha:
        raise SystemExit(f"HATA: prompt sha256 uyuşmuyor ({psha} ≠ {a.sha})")
    P = json.loads(praw.decode("utf-8"))
    v1 = psha == hashlib.sha256(lz.PROMPT.read_bytes()).hexdigest()
    mesajlar = lz.mesajlar if v1 else ps.mesajlar
    obv = Path(a.onbellek_val) if Path(a.onbellek_val).is_absolute() else ortak.WS / a.onbellek_val
    obt = (Path(a.onbellek_test) if Path(a.onbellek_test).is_absolute() else ortak.WS / a.onbellek_test) \
        if a.onbellek_test else rd / "onbellek_test"
    if obt.resolve() == oo.ONBELLEK_KALICI.resolve():
        raise SystemExit("HATA: val önbelleği üzerine test yazılamaz")
    obt.mkdir(parents=True, exist_ok=True)

    import numpy as np
    import torch
    import transformers
    from transformers import AutoModelForCausalLM, AutoTokenizer
    torch.set_num_threads(a.threads)
    t0 = time.time()
    tok = AutoTokenizer.from_pretrained(lz.MODEL, revision=lz.MODEL_REV)
    model = AutoModelForCausalLM.from_pretrained(lz.MODEL, revision=lz.MODEL_REV, dtype=torch.float32)
    model.eval()
    t_yukle = time.time() - t0
    pad = tok.pad_token_id if tok.pad_token_id is not None else tok.eos_token_id
    print(f"[k5-llm] {a.varyant} transformers {transformers.__version__} torch {torch.__version__} "
          f"threads={torch.get_num_threads()} prompt={ppath.name} sha={psha[:12]} v1={v1} val_önbellek={obv.name} "
          f"test_önbellek={obt} ag_alt1000={a.ag_alt1000} test_limit={a.test_limit} test_etiket={a.test_etiket}")

    def kodla(st, metinler):
        out = []
        for mt in metinler:
            s = tok.apply_chat_template(mesajlar(P, st, mt), tokenize=False, add_generation_prompt=True)
            out.append(tok(s, add_special_tokens=False)["input_ids"])
        return out

    @torch.inference_mode()
    def puanla(ids_list, etiket_ids, ilerleme=None):
        """llm_skor_onbellek.puanla ile birebir (kopya)."""
        N, K = len(ids_list), len(etiket_ids)
        ilk = [e[0] for e in etiket_ids]
        cok = [k for k, e in enumerate(etiket_ids) if len(e) > 1]
        S = np.zeros((N, K), dtype=np.float64)
        sira = sorted(range(N), key=lambda i: len(ids_list[i]))
        for b0 in range(0, N, a.batch):
            idx = sira[b0:b0 + a.batch]
            L = max(len(ids_list[i]) for i in idx)
            inp = torch.full((len(idx), L), pad, dtype=torch.long)
            msk = torch.zeros((len(idx), L), dtype=torch.long)
            for r, i in enumerate(idx):
                x = ids_list[i]
                inp[r, L - len(x):] = torch.tensor(x); msk[r, L - len(x):] = 1
            pos = (msk.cumsum(-1) - 1).clamp(min=0)
            lg = model(input_ids=inp, attention_mask=msk, position_ids=pos, logits_to_keep=1).logits[:, -1, :]
            lp = torch.log_softmax(lg.float(), dim=-1)
            for r, i in enumerate(idx):
                S[i, :] = lp[r, ilk].double().numpy()
            if ilerleme:
                ilerleme(b0 + len(idx))
        for k in cok:
            e = etiket_ids[k]
            for i in range(N):
                x = torch.tensor([ids_list[i] + e])
                lg = model(input_ids=x).logits[0]
                lp = torch.log_softmax(lg.float(), dim=-1)
                n0 = len(ids_list[i])
                S[i, k] = sum(float(lp[n0 - 1 + j, e[j]]) for j in range(len(e)))
                if ilerleme and i % 50 == 49:          # yalnız kalp atışı (kural sabit_sn); sayısal etkisi yok
                    ilerleme(N + k * N + i + 1)
            if ilerleme:
                ilerleme(N + (k + 1) * N)
        return S, ("ilk-jeton (tam etiket olasılığına eşit)" if not cok else "toplam log-olasılık (çok jetonlu etiket var)")

    m, TEST = {}, {}
    adim = 0
    uyum, dlp = [], []
    U0 = oo.u_alt_kume(0)[: a.u_n]
    for st in setler:
        man = oo.manifest_oku(obv, st)
        assert man and man.get("tamam"), f"{st}: val önbelleği yok: {obv}"
        assert man["imza"]["prompt_sha256"] == psha, f"{st}: val önbelleği başka prompt'a ait"
        ad = man["etiketler"]; K = len(ad)
        verb = P["setler"][st]["verbalizer"]
        etiket_ids = [tok.encode(v, add_special_tokens=False) for v in verb]
        assert etiket_ids == man["etiket_jeton_ids"], f"{st}: etiket jetonları önbellekle uyuşmuyor"
        # ---------- önsel U0[:n] (val aşamasıyla aynı) ----------
        if v1:
            Su, iu = oo.onbellek_oku(obv, st, "u2000")
            upos = {int(u): j for j, u in enumerate(iu)}
            b = Su[[upos[u] for u in U0]].mean(0)
        else:
            Su, iu = oo.onbellek_oku(obv, st, f"u{a.u_n}")
            assert [int(x) for x in iu] == list(U0), f"{st}: u{a.u_n} indeksleri U0 değil"
            b = Su.mean(0)
        # ---------- VAL YENİDEN-ÜRETİM ----------
        Sv, iv = oo.onbellek_oku(obv, st, "val")
        vpos = {int(v): j for j, v in enumerate(iv)}
        val_rows = ortak.jsonl_oku(ortak.DATA / st / "val.jsonl")
        vidx = oo.tabakali_indeks(val_rows, a.val_denetim_n)
        ids_v = kodla(st, [val_rows[i]["text"] for i in vidx])
        t1 = time.time()
        Sval, yontem = puanla(ids_v, etiket_ids)
        t_v = time.time() - t1
        R = Sv[[vpos[i] for i in vidx]]
        u = float((R.argmax(1) == Sval.argmax(1)).mean())
        d = float(np.abs(R - Sval).max())
        uyum.append(u); dlp.append(d)
        gv = [int(val_rows[i]["label"]) for i in vidx]          # val etiketi (test değil)
        m[f"valrep_uyum_{st}"] = u
        m[f"valrep_maxdlogp_{st}"] = d
        m[f"valrep_n_{st}"] = len(vidx)
        m[f"val_acc_{st}"] = ortak.metrikler(gv, [int(x) for x in Sval.argmax(1)], K)[0]
        m[f"valrep_acc_fark_{st}"] = m[f"val_acc_{st}"] - ortak.metrikler(gv, [int(x) for x in R.argmax(1)], K)[0]
        m[f"kal_val_acc_{st}"] = ortak.metrikler(gv, [int(x) for x in (Sval - b).argmax(1)], K)[0]
        m[f"val_ornek_basina_ms_{st}"] = round(1000 * t_v / max(1, len(vidx)), 3)
        print(f"[k5-llm] {st}: VAL yeniden-üretim n={len(vidx)} uyum={u:.4f} max|Δlogp|={d:.2e} "
              f"val_acc(alt)={m[f'val_acc_{st}']:.4f} ({1000 * t_v / max(1, len(vidx)):.0f} ms/örn)")
        # ---------- TEST (etiketsiz) ----------
        idx = k5.test_secimi(st, a.ag_alt1000, a.test_limit)
        tum = k5.test_metin_oku(st)
        tx = [tum[i] for i in idx]
        imza = {"model_rev": lz.MODEL_REV, "prompt_sha256": psha, "batch": a.batch, "dtype": "float32",
                "test_metin_sha256": k5.manifest()["test_metin_sha256"][st],
                "idx_sha256": oo.sha256_metin_listesi([str(i) for i in idx]), "n": len(idx)}
        lp_yol, ix_yol = oo.onbellek_yol(obt, st, "test")
        tman_yol = obt / f"onbellek_{st}_test.json"
        tman = json.loads(tman_yol.read_text(encoding="utf-8")) if tman_yol.exists() else None
        if a.devam and tman and tman.get("imza") == imza and lp_yol.exists() and \
                oo.sha256_dosya(lp_yol) == tman["dosya_sha256"][lp_yol.name]:
            S = np.load(lp_yol); t_t = tman["sure_sn"]; devam = True
            print(f"[k5-llm] {st}: test önbellekte tamam (imza aynı) → yeniden puanlanmadı (--devam)")
        else:
            ids_t = kodla(st, tx)

            def ilerleme(n, _st=st, _ofs=adim):
                ortak.progress(rd, adim=_ofs + n, set=_st, asama="test_puanlama", n_toplam=len(tx))
            t1 = time.time()
            S, yontem = puanla(ids_t, etiket_ids, ilerleme)
            t_t = round(time.time() - t1, 3); devam = False
            kaydet_atomik(lp_yol, S); kaydet_atomik(ix_yol, np.asarray(idx, dtype=np.int64))
            ortak.atomik_json(tman_yol, {"set": st, "tamam": True, "imza": imza, "sure_sn": t_t, "puanlama": yontem,
                                         "etiketler": ad, "verbalizer": verb, "etiket_jeton_ids": etiket_ids,
                                         "ag_alt1000": bool(a.ag_alt1000 and st == "agnews"), "test_limit": a.test_limit,
                                         "dosya_sha256": {lp_yol.name: oo.sha256_dosya(lp_yol),
                                                          ix_yol.name: oo.sha256_dosya(ix_yol)},
                                         "olusturan_run": rd.name, "val_onbellek": str(obv)})
        adim += len(tx)
        Sk = S - b
        pred = [int(x) for x in S.argmax(1)]; pred_k = [int(x) for x in Sk.argmax(1)]
        prob = oo.softmax_satir(S); prob_k = oo.softmax_satir(Sk)
        m[f"testmetin_n_{st}"] = len(idx)
        m[f"testmetin_cogunluk_orani_{st}"] = k5.cogunluk(pred, K)
        m[f"kal_testmetin_cogunluk_orani_{st}"] = k5.cogunluk(pred_k, K)
        m[f"testmetin_logp_sonlu_{st}"] = int(k5.sonlu_mu(S))
        m[f"testmetin_etiket_kutlesi_{st}"] = float(np.exp(S).sum(1).mean())
        m[f"testmetin_ornek_basina_ms_{st}"] = round(1000 * t_t / max(1, len(idx)), 3)
        m[f"testmetin_onbellekten_devam_{st}"] = int(devam)
        m[f"testmetin_kume_{st}"] = "alt1000" if (st == "agnews" and a.ag_alt1000) else ("tam" if not a.test_limit else f"limit{a.test_limit}")
        for c in range(K):
            m[f"kal_onsel_{st}_{c}"] = float(b[c])
        TEST[st] = dict(idx=idx, tx=tx, S=S, Sk=Sk, pred=pred, pred_k=pred_k, prob=prob, prob_k=prob_k, ad=ad)
        ortak.progress(rd, adim=adim, set=st, asama="set_bitti")
        print(f"[k5-llm] {st}: test n={len(idx)} {m[f'testmetin_ornek_basina_ms_{st}']:.0f} ms/örn kütle="
              f"{m[f'testmetin_etiket_kutlesi_{st}']:.3f} çoğunluk ham {m[f'testmetin_cogunluk_orani_{st}']:.3f} "
              f"kal {m[f'kal_testmetin_cogunluk_orani_{st}']:.3f}")
    m["valrep_uyum_min"] = min(uyum)
    m["valrep_maxdlogp"] = max(dlp)
    m["valrep_tekrarlanamadi"] = int(min(uyum) < 1.0)
    m["val_acc_ort"] = sum(m[f"val_acc_{s}"] for s in setler) / len(setler)
    m["kal_val_acc_ort"] = sum(m[f"kal_val_acc_{s}"] for s in setler) / len(setler)
    m["g2_min_testmetin_etiket_kutlesi"] = min(m[f"testmetin_etiket_kutlesi_{s}"] for s in setler)
    m["denetim_etiketli_testjsonl_erisim_tahmin_sonu"] = ERISIM.test_sayisi()
    # ---------- TEST ETİKETİ (yalnız aşama 3) ----------
    alt = k5.alt1000() if ("agnews" in setler and not a.ag_alt1000) else None
    for st in setler:
        T = TEST[st]; ad = T["ad"]; K = len(ad)
        satir = [{"pred": T["pred"][j], "pred_kal": T["pred_k"][j],
                  "skorlar": [round(float(x), 6) for x in T["prob"][j]],
                  "skorlar_kal": [round(float(x), 6) for x in T["prob_k"][j]],
                  "logp": [float(x) for x in T["S"][j]]} for j in range(len(T["idx"]))]
        gold = None
        if a.test_etiket:
            gold = k5.test_etiket_oku(st, T["idx"], T["tx"])
            on_ek = "_alt1000" if (st == "agnews" and a.ag_alt1000) else ""
            mm = {}
            k5.test_metrikleri(mm, "test_", st, gold, T["pred"], T["prob"], K,
                               alt_idx=(alt if st == "agnews" else None), idx=T["idx"])
            k5.test_metrikleri(mm, "kal_test_", st, gold, T["pred_k"], T["prob_k"], K,
                               alt_idx=(alt if st == "agnews" else None), idx=T["idx"])
            for k_, v_ in mm.items():   # alt1000 koşumunda AG anahtarları *_agnews_alt1000 adını alır
                if on_ek and k_.endswith("_agnews"):
                    k_ = k_ + on_ek
                m[k_] = v_
            m[f"n_test_{st}"] = len(gold)
            print(f"[k5-llm] {st}: test_acc ham={m.get(f'test_acc_{st}{on_ek}'):.4f} kal={m.get(f'kal_test_acc_{st}{on_ek}'):.4f} "
                  f"n={len(gold)}{' (alt1000)' if on_ek else ''}")
            for j in range(len(satir)):
                satir[j]["gold_ad"] = ad[gold[j]]
        k5.preds_test_yaz(rd, st, T["idx"], T["tx"], gold, satir)
    if a.test_etiket:
        for on in ("test_", "kal_test_"):
            k5.ortalamalar(m, on, setler)
            if a.ag_alt1000 and f"{on}acc_ort_alt1000" in m:
                m[f"{on}acc_ort"] = m[f"{on}acc_ort_alt1000"]           # tanım: AG alt1000 ile (aşağıda beyan)
                m[f"{on}f1macro_ort"] = m[f"{on}f1macro_ort_alt1000"]
        m["test_acc_ort_tanim"] = "SST-2/CR/TREC tam + AG alt1000" if a.ag_alt1000 else "4 set tam test"
    m["k5_etiket_okundu"] = int(bool(a.test_etiket))
    m["denetim_etiketli_testjsonl_erisim"] = ERISIM.test_sayisi()
    m["egitim_sure_sn"] = 0.0
    m["model_yukleme_sn"] = round(t_yukle, 2)
    m["param_sayisi"] = int(sum(p.numel() for p in model.parameters()))
    m["seed"] = a.seed
    m["cihaz"] = ortak.CIHAZ
    m["model_rev"] = lz.MODEL_REV
    m["prompt_sha256"] = psha
    m["prompt_dosya"] = str(ppath.relative_to(ortak.WS))
    m["u_onsel"] = f"U0[:{a.u_n}]"
    m["onbellek_test_dizin"] = str(obt)
    m["k5_varyant"] = a.varyant
    m["k5_kol"] = a.kol
    k5.kol_kopya(m, a.kol)
    ortak.atomik_json(rd / "dosya_erisim_k5.json", {"acilan_data_dosyalari": ERISIM.acilan})
    ortak.atomik_json(rd / "metrics.json", m)
    print(f"[k5-llm] {a.varyant}: valrep_uyum_min={m['valrep_uyum_min']:.4f} max|Δlogp|={m['valrep_maxdlogp']:.2e} "
          f"test.jsonl erişim={m['denetim_etiketli_testjsonl_erisim']}"
          + (f" test_acc_ort ham={m['test_acc_ort']:.4f} kal={m['kal_test_acc_ort']:.4f}" if a.test_etiket else ""))


if __name__ == "__main__":
    main()
