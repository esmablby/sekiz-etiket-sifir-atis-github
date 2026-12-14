# -*- coding: utf-8 -*-
"""rakip_kos.py — K3 baseline_setfit: resmî `setfit==1.2.0` paketi (huggingface/setfit tag v1.2.0,
commit 6cb5556359ca558c6321e34986cf0b37320042af) ile SetFit 8-shot, makale protokolü (Tunstall vd. 2022).
Rakip koduna dokunulmaz; bu betik yalnız çağırır ve metrics.json köprüsünü yazar.

Bir koşum = bir seed × N set. Seed k → data/<set>/fewshot_8_seed{k}.jsonl + torch/np/random/setfit seed = k.

Kullanım:
  $PY scripts/rakip_kos.py --seed 0 --setler sst2,cr,trec,agnews --split val --out {RUN_DIR}
  [--limit 20]  (duman: set başına ilk 20 val örneği; eğitim TAM — kısaltılmaz)

Protokol (makale ↔ resmî betik scripts/setfit/run_fewshot.py ↔ biz) için bkz. rakip/KURULUM.md.
"""
import argparse
import random
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ortak  # noqa: E402

ortak.ortam_varsayilanlari()

GOVDE = "sentence-transformers/paraphrase-mpnet-base-v2"
GOVDE_REV = "6cc9279c672dc57f94445ef259b28a1b736fec8f"
# Makale/resmî betik varsayılanları
NUM_ITERATIONS = 20        # R=20 → 20·N pozitif + 20·N negatif çift (setfit<1.0 davranışı)
BATCH = 16
EPOCH = 1
BODY_LR = 2e-5             # resmî run_fewshot.py --lr 1e-3'ü trainer'a GEÇİRMEZ → etkin lr = SetFitTrainer varsayılanı 2e-5
MAX_SEQ = 256
WARMUP = 0.1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--setler", default=",".join(ortak.SETLER))
    ap.add_argument("--split", default="val")
    ap.add_argument("--varyant", default="baseline_setfit")
    ap.add_argument("--out", required=True)
    ap.add_argument("--limit", type=int, default=0, help="değerlendirme örneği sınırı (duman); eğitim kısaltılmaz")
    ap.add_argument("--threads", type=int, default=4)
    a = ap.parse_args()
    ortak.test_kilidi(a.split, a.varyant)
    rd = ortak.run_dir(a.out)
    setler = [s.strip() for s in a.setler.split(",") if s.strip()]

    import numpy as np
    import torch
    from datasets import Dataset
    from setfit import SetFitModel, Trainer, TrainingArguments
    from transformers import TrainerCallback
    import setfit
    torch.set_num_threads(a.threads)
    pre = a.split  # metrik ön eki: val_… (test yalnız -test varyantında)

    class Ilerleme(TrainerCallback):
        def __init__(self):
            self.ofset, self.st = 0, ""
        def on_log(self, args, state, control, logs=None, **kw):
            logs = logs or {}
            loss = logs.get("embedding_loss", logs.get("loss"))
            ortak.progress(rd, adim=self.ofset + int(state.global_step), set=self.st,
                           loss=float(loss) if loss is not None else None, asama="egitim")

    cb = Ilerleme()
    m = {}
    alt = {}
    egitim_top, cikarim_top = 0.0, 0.0
    param = None
    print(f"[setfit] setfit {setfit.__version__} torch {torch.__version__} seed={a.seed} setler={setler} "
          f"split={a.split} limit={a.limit or 'yok'} threads={torch.get_num_threads()}")
    for st in setler:
        random.seed(a.seed); np.random.seed(a.seed); torch.manual_seed(a.seed)
        tr = ortak.jsonl_oku(ortak.DATA / st / f"fewshot_8_seed{a.seed}.jsonl")
        ad = ortak.etiketler(st)
        ds = Dataset.from_dict({"text": [r["text"] for r in tr], "label": [int(r["label"]) for r in tr]})
        model = SetFitModel.from_pretrained(GOVDE, revision=GOVDE_REV)
        model.model_body.max_seq_length = MAX_SEQ
        args = TrainingArguments(batch_size=BATCH, num_epochs=EPOCH, num_iterations=NUM_ITERATIONS,
                                 body_learning_rate=BODY_LR, max_length=MAX_SEQ, warmup_proportion=WARMUP,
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
        pred = [int(i) for i in proba.argmax(1)]
        # head.classes_ etiket tamsayılarıyla aynı sırada mı? (LogisticRegression classes_ sıralı tamsayılar)
        cls = list(getattr(model.model_head, "classes_", range(len(ad))))
        pred = [int(cls[i]) for i in pred]
        acc, f1m, sinif, ent, cog = ortak.metrikler(gold, pred, len(ad))
        m[f"{pre}_acc_{st}"] = acc
        m[f"setfit_{pre}_acc_{st}"] = acc   # kola özgü kopya: beklenti 'ikincil_aralik' yalnız SetFit koşumlarını bağlasın
        m[f"{pre}_f1macro_{st}"] = f1m
        m[f"egitim_sure_sn_{st}"] = round(t_eg, 2)
        m[f"ornek_basina_ms_{st}"] = round(1000 * t_ci / max(1, len(texts)), 3)
        m[f"n_{pre}_{st}"] = len(texts)
        m[f"n_egitim_cift_{st}"] = 2 * NUM_ITERATIONS * len(tr)
        m[f"{pre}_cogunluk_orani_{st}"] = cog
        m[f"{pre}_tahmin_entropi_{st}"] = ent
        for c, x in enumerate(sinif):
            if x == x:  # NaN değil (sınıf değerlendirme kümesinde var)
                alt[f"{st}_{ad[c]}"] = x
        egitim_top += t_eg; cikarim_top += t_ci
        if param is None:
            param = sum(p.numel() for p in model.model_body.parameters())
        ortak.preds_yaz(rd, st, texts, gold, pred, proba, ad)
        ortak.progress(rd, adim=cb.ofset, set=st, asama="degerlendirme", **{f"{pre}_acc": acc,
                       "val_sans_ustu": acc - ortak.SANS[st]})
        print(f"[setfit] {st}: {pre}_acc={acc:.4f} f1m={f1m:.4f} egitim={t_eg:.1f}s "
              f"cikarim={1000*t_ci/max(1,len(texts)):.1f}ms/örnek n={len(texts)} çift={2*NUM_ITERATIONS*len(tr)}")
        del trainer, model
    if pre == "val":
        ortak.ortalama_ekle(m, setler)
    else:
        m["test_acc_ort"] = sum(m[f"test_acc_{s}"] for s in setler) / len(setler)
        m["test_f1macro_ort"] = sum(m[f"test_f1macro_{s}"] for s in setler) / len(setler)
    m["egitim_sure_sn"] = round(egitim_top, 2)
    m["cikarim_sure_sn"] = round(cikarim_top, 2)
    m["param_sayisi"] = int(param)
    m["seed"] = a.seed
    m["cihaz"] = ortak.CIHAZ
    m["govde_rev"] = GOVDE_REV
    m["setfit_surum"] = setfit.__version__
    m["alt_grup"] = alt
    ortak.atomik_json(rd / "metrics.json", m)
    print(f"[setfit] {pre}_acc_ort={m.get(pre + '_acc_ort'):.4f} → {rd / 'metrics.json'}")


if __name__ == "__main__":
    main()
