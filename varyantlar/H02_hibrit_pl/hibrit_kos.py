# -*- coding: utf-8 -*-
"""hibrit_kos.py — H02 (H02_hibrit_pl8, --mod hibrit) ve H03 (H03_sifir_etiket_pl8, --mod sifir_etiket).

scripts/rakip_kos.py'nin (baseline_setfit) eğitim döngüsünün kopyasıdır; TEK diff eğitim listesidir:
  hibrit       : fewshot_8_seed{k} ∪ P_k
  sifir_etiket : P_k (0 insan etiketi)
Hiperparametreler (GOVDE, GOVDE_REV, NUM_ITERATIONS, BATCH, EPOCH, BODY_LR, MAX_SEQ, WARMUP) rakip_kos'tan
İÇE AKTARILIR. Rakip kodu (setfit paketi) ve scripts/ değişmez. P_k = pseudo_sec.sec(st, k) (deterministik);
tam önbellekte WS/data/<set>/pseudo_llm0_k8_seed{k}.jsonl'a yazılır ya da (varsa) aynı olduğu doğrulanır;
limitli/geçici önbellekte {RUN_DIR}/P/<set>/ altına yazılır. Bu betik gold dosyası AÇMAZ; P_k saflığı
eğitim+değerlendirme bittikten sonra ayrı süreçte pseudo_denetim.py ile ölçülüp metrics'e kopyalanır (yalnız analiz).

Kullanım:
  $PY varyantlar/H02_hibrit_pl/hibrit_kos.py --mod hibrit --seed k --out {RUN_DIR} [--setler sst2] [--limit 20]
      [--onbellek DIR] [--pseudo-kok DIR]
  --num-iterations: YALNIZ yerel kod-yolu dumanı içindir (kuyrukta KULLANILMAZ; varsayılan = rakip_kos.NUM_ITERATIONS).
"""
import argparse
import json
import random
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "llm_onbellek"))
sys.path.insert(0, str(HERE))
import ortak_onbellek as oo  # noqa: E402
from ortak_onbellek import ortak  # noqa: E402

ortak.ortam_varsayilanlari()
ERISIM = oo.DosyaErisimGunlugu()
import rakip_kos as rk  # noqa: E402  (yalnız sabitler)
import pseudo_sec  # noqa: E402

VARSAYILAN_AD = {"hibrit": "H02_hibrit_pl8", "sifir_etiket": "H03_sifir_etiket_pl8"}
ON_EK = {"hibrit": "h02", "sifir_etiket": "h03"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mod", required=True, choices=["hibrit", "sifir_etiket"])
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--setler", default=",".join(ortak.SETLER))
    ap.add_argument("--split", default="val")
    ap.add_argument("--varyant", default=None)
    ap.add_argument("--out", required=True)
    ap.add_argument("--limit", type=int, default=0, help="değerlendirme örneği sınırı (tabakalı); eğitim kısaltılmaz")
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--onbellek", default=str(oo.ONBELLEK_KALICI))
    ap.add_argument("--pseudo-kok", default=None)
    ap.add_argument("--num-iterations", type=int, default=rk.NUM_ITERATIONS)
    a = ap.parse_args()
    varyant = a.varyant or VARSAYILAN_AD[a.mod]
    ortak.test_kilidi(a.split, varyant)
    rd = ortak.run_dir(a.out)
    setler = [s.strip() for s in a.setler.split(",") if s.strip()]
    ob = Path(a.onbellek)
    on = ON_EK[a.mod]

    import numpy as np
    import torch
    from datasets import Dataset
    from setfit import SetFitModel, Trainer, TrainingArguments
    from transformers import TrainerCallback
    import setfit
    torch.set_num_threads(a.threads)
    pre = a.split

    class Ilerleme(TrainerCallback):
        def __init__(self):
            self.ofset, self.st = 0, ""

        def on_log(self, args, state, control, logs=None, **kw):
            logs = logs or {}
            loss = logs.get("embedding_loss", logs.get("loss"))
            ortak.progress(rd, adim=self.ofset + int(state.global_step), set=self.st,
                           loss=float(loss) if loss is not None else None, asama="egitim")

    cb = Ilerleme()
    m, alt = {}, {}
    egitim_top, cikarim_top = 0.0, 0.0
    param = None
    pseudo_yollari = []
    n_gold_top = 0
    print(f"[{on}] mod={a.mod} varyant={varyant} setfit {setfit.__version__} seed={a.seed} setler={setler} "
          f"limit={a.limit or 'yok'} R={a.num_iterations} önbellek={ob}")
    for st in setler:
        # --- P_k (önce: seçim deterministik, seed'den bağımsız rastgele durum) ---
        P, meta = pseudo_sec.sec(st, a.seed, ob)
        tam = meta["n_u_onbellek"] == oo.U_N
        kok = Path(a.pseudo_kok) if a.pseudo_kok else (ortak.DATA if tam else rd / "P")
        pyol = pseudo_sec.pseudo_dosya(kok, st, a.seed)
        psha, pdurum = pseudo_sec.yaz_veya_dogrula(P, meta, pyol)
        pseudo_yollari.append(pyol)
        random.seed(a.seed); np.random.seed(a.seed); torch.manual_seed(a.seed)
        gold_tr = ortak.jsonl_oku(ortak.DATA / st / f"fewshot_8_seed{a.seed}.jsonl") if a.mod == "hibrit" else []
        tr = [{"text": r["text"], "label": int(r["label"])} for r in gold_tr] + \
             [{"text": r["text"], "label": int(r["label"])} for r in P]          # TEK DIFF: eğitim listesi
        n_gold_top += len(gold_tr)
        ad = ortak.etiketler(st)
        ds = Dataset.from_dict({"text": [r["text"] for r in tr], "label": [r["label"] for r in tr]})
        model = SetFitModel.from_pretrained(rk.GOVDE, revision=rk.GOVDE_REV)
        model.model_body.max_seq_length = rk.MAX_SEQ
        args = TrainingArguments(batch_size=rk.BATCH, num_epochs=rk.EPOCH, num_iterations=a.num_iterations,
                                 body_learning_rate=rk.BODY_LR, max_length=rk.MAX_SEQ, warmup_proportion=rk.WARMUP,
                                 seed=a.seed, report_to="none", save_strategy="no", eval_strategy="no",
                                 logging_steps=10, show_progress_bar=False, output_dir=str(rd / "checkpoints"))
        cb.st = st
        trainer = Trainer(model=model, args=args, train_dataset=ds, callbacks=[cb])
        t0 = time.time()
        trainer.train()
        t_eg = time.time() - t0
        cb.ofset += trainer.state.global_step if getattr(trainer, "state", None) else 0
        texts, gold = ortak.degerlendirme_verisi(st, a.split, a.limit)
        t1 = time.time()
        proba = np.asarray(model.predict_proba(texts, batch_size=64, as_numpy=True, show_progress_bar=False))
        t_ci = time.time() - t1
        cls = list(getattr(model.model_head, "classes_", range(len(ad))))
        pred = [int(cls[i]) for i in proba.argmax(1)]
        acc, f1m, sinif, ent, cog = ortak.metrikler(gold, pred, len(ad))
        m[f"{pre}_acc_{st}"] = acc
        m[f"{on}_{pre}_acc_{st}"] = acc
        m[f"{pre}_f1macro_{st}"] = f1m
        m[f"egitim_sure_sn_{st}"] = round(t_eg, 2)
        m[f"ornek_basina_ms_{st}"] = round(1000 * t_ci / max(1, len(texts)), 3)
        m[f"n_{pre}_{st}"] = len(texts)
        m[f"n_egitim_{st}"] = len(tr)
        m[f"n_gold_egitim_{st}"] = len(gold_tr)
        m[f"n_pseudo_{st}"] = len(P)
        m[f"n_egitim_cift_{st}"] = 2 * a.num_iterations * len(tr)
        m[f"n_sinif_egitim_{st}"] = len(set(r["label"] for r in tr))
        m[f"pseudo_sha256_{st}"] = psha
        m[f"pseudo_dosya_{st}"] = str(pyol)
        m[f"pseudo_dosya_durum_{st}"] = pdurum
        for cad, say in meta["aday_sayisi"].items():
            m[f"pseudo_aday_{st}_{cad}"] = say
        m[f"{pre}_cogunluk_orani_{st}"] = cog
        m[f"{pre}_tahmin_entropi_{st}"] = ent
        m[f"{pre}_tv_{st}"] = oo.tv_mesafe(pred, gold, len(ad))
        for c, x in enumerate(sinif):
            if x == x:
                alt[f"{st}_{ad[c]}"] = x
        egitim_top += t_eg; cikarim_top += t_ci
        if param is None:
            param = sum(p.numel() for p in model.model_body.parameters())
        # preds: sınıf sütunu eksikse (P_k'de olmayan sınıf) olasılık 0 ile tam K'ya genişlet
        full = np.zeros((len(texts), len(ad)))
        for j, c in enumerate(cls):
            full[:, int(c)] = proba[:, j]
        ortak.preds_yaz(rd, st, texts, gold, pred, full, ad)
        ortak.progress(rd, adim=cb.ofset, set=st, asama="degerlendirme", **{f"{pre}_acc": acc,
                       "val_sans_ustu": acc - ortak.SANS[st]})
        print(f"[{on}] {st}: {pre}_acc={acc:.4f} f1m={f1m:.4f} egitim={t_eg:.1f}s n_egitim={len(tr)} "
              f"(gold {len(gold_tr)} + P {len(P)}) çift={2*a.num_iterations*len(tr)} P_sha={psha[:12]} {pdurum}")
        del trainer, model
    ortak.ortalama_ekle(m, setler)
    m[f"{on}_val_acc_ort"] = m["val_acc_ort"]
    m["egitim_sure_sn"] = round(egitim_top, 2)
    m["cikarim_sure_sn"] = round(cikarim_top, 2)
    m["n_gold_egitim"] = n_gold_top
    m["param_sayisi"] = int(param)
    m["seed"] = a.seed
    m["mod"] = a.mod
    m["num_iterations"] = a.num_iterations
    m["cihaz"] = ortak.CIHAZ
    m["govde_rev"] = rk.GOVDE_REV
    m["setfit_surum"] = setfit.__version__
    m["onbellek_dizin"] = str(ob)
    # ebeveyn (baseline_setfit aynı seed, aşama 3) ile süre oranı — kart öldürme (iii): > 3× → DUR
    ebe = ortak.WS / "runs" / oo.EBEVEYN_SF.get(a.seed, "") / "metrics.json"
    if ebe.exists():
        em = json.loads(ebe.read_text(encoding="utf-8"))
        eb = sum(em.get(f"egitim_sure_sn_{s}", 0.0) for s in setler)
        m["egitim_sure_orani_ebeveyn"] = round(egitim_top / eb, 3) if eb else None
        m[f"{on}_egitim_sure_orani"] = m["egitim_sure_orani_ebeveyn"]     # kola özgü (beklenti kuralı)
        m["ebeveyn_run"] = oo.EBEVEYN_SF[a.seed]
    m[f"{on}_n_gold_egitim"] = n_gold_top
    m["denetim_gold_dosya_erisim"] = ERISIM.gold_sayisi()       # bu süreç (eğitim) gold açmadı mı?
    m["denetim_test_dosya_erisim"] = ERISIM.test_sayisi()
    m["alt_grup"] = alt
    ortak.atomik_json(rd / "metrics.json", m)                    # önce eğitim metrikleri (denetim çökerse kaybolmasın)
    # --- yalnız analiz: P_k saflığı (ayrı süreç; gold'u o açar) ---
    try:
        out = rd / "pseudo_denetim.json"
        cmd = [sys.executable, str(HERE / "pseudo_denetim.py"), "--out", str(out)]
        for p in pseudo_yollari:
            cmd += ["--pseudo", str(p)]
        subprocess.run(cmd, check=True)
        d = json.loads(out.read_text(encoding="utf-8"))
        for st, v in d.items():
            m[f"pseudo_dogruluk_{st}"] = v["dogruluk"]
            for kk, x in v.items():
                if kk.startswith("sinif_") and x is not None:
                    m[f"pseudo_dogruluk_{st}_{kk}"] = x
        m["pseudo_dogruluk_not"] = "yalnız analiz (pseudo_denetim.py, ayrı süreç); seçim/eğitimde kullanılmadı"
    except Exception as e:  # noqa: BLE001
        m["pseudo_denetim_hata"] = str(e)
    ortak.atomik_json(rd / "dosya_erisim.json", {"acilan_data_dosyalari": ERISIM.acilan})
    ortak.atomik_json(rd / "metrics.json", m)
    print(f"[{on}] {pre}_acc_ort={m['val_acc_ort']:.4f} egitim={egitim_top:.0f}s "
          f"oran={m.get('egitim_sure_orani_ebeveyn')} gold_erişim={m['denetim_gold_dosya_erisim']} → {rd / 'metrics.json'}")


if __name__ == "__main__":
    main()
