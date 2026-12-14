# -*- coding: utf-8 -*-
"""llm_zeroshot.py — K3 baseline_llm0: Qwen2.5-1.5B-Instruct sıfır-atış, SABİT prompt v1
(scripts/prompts/prompt_v1.json), sohbet şablonu, ETİKET-OLABİLİRLİK puanlaması (kapalı küme → ayrıştırma
hatası yok), deterministik (eğitim yok, örnekleme yok, torch.inference_mode).

Puanlama: asistan önekinden sonra her etiket sözcüğünün log-olasılığı (tam sözlük üzerinde log_softmax).
  - Tüm etiketler tek jetonsa (prompt v1'de DÖRT SETTE DE ÖYLE; AG News'te 'Sci/Tech' 3 jeton olduğu için
    literatür standardı 'Technology' seçildi) tek ileri geçişin son konum logit'i yeterlidir ve bu
    TAM etiket dizisi log-olasılığına eşittir (yaklaşım yok; toplam = ortalama = ilk jeton).
  - Çok jetonlu etiket varsa yedek yol: toplam log-olasılık (çıpa §2.3: ana = toplam; ortalama ek analiz),
    etiket devamı ayrı ileri geçişle hesaplanır.
  Tahmin = argmax; skorlar = etiket kümesi üzerinde yeniden normalize olasılıklar (Zhao 2021 "renormalised").

Seed sonucu DEĞİŞTİRMEZ (eğitim yok) → R5 "seed'ler farklı" kuralının bilinçli istisnası; tek koşum (seed 0)
+ içerde determinizm kontrolü (aynı 20 örnek iki kez puanlanır, tahminler ve skorlar karşılaştırılır).

Kullanım:
  $PY scripts/llm_zeroshot.py --seed 0 --setler sst2,cr,trec,agnews --split val --out {RUN_DIR} [--limit 100]
      [--dtype float32|bfloat16] [--batch 8]
"""
import argparse
import hashlib
import json
import math
import random
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ortak  # noqa: E402

ortak.ortam_varsayilanlari()

MODEL = "Qwen/Qwen2.5-1.5B-Instruct"
MODEL_REV = "989aa7980e4cf806f80c7fef2b1adb7bc71aa306"
PROMPT = Path(__file__).resolve().parent / "prompts" / "prompt_v1.json"


def mesajlar(P, st, metin):
    s = P["setler"][st]
    u = P["kullanici_sablonu"].format(talimat=s["talimat"], etiket_listesi=", ".join(s["verbalizer"]),
                                      etiket_aciklama=s["etiket_aciklama"], metin=metin)
    return [{"role": "system", "content": P["system"]}, {"role": "user", "content": u}]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--setler", default=",".join(ortak.SETLER))
    ap.add_argument("--split", default="val")
    ap.add_argument("--varyant", default="baseline_llm0")
    ap.add_argument("--out", required=True)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--dtype", default="float32", choices=["float32", "bfloat16"])
    ap.add_argument("--batch", type=int, default=8)
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--determinizm-n", type=int, default=20)
    a = ap.parse_args()
    ortak.test_kilidi(a.split, a.varyant)
    rd = ortak.run_dir(a.out)
    setler = [s.strip() for s in a.setler.split(",") if s.strip()]

    import numpy as np
    import torch
    import transformers
    from transformers import AutoModelForCausalLM, AutoTokenizer
    torch.set_num_threads(a.threads)
    random.seed(a.seed); np.random.seed(a.seed); torch.manual_seed(a.seed)  # etkisiz (eğitim/örnekleme yok); kayıt için
    pre = a.split
    praw = PROMPT.read_bytes()
    psha = hashlib.sha256(praw).hexdigest()
    P = json.loads(praw.decode("utf-8"))
    dt = {"float32": torch.float32, "bfloat16": torch.bfloat16}[a.dtype]

    t0 = time.time()
    tok = AutoTokenizer.from_pretrained(MODEL, revision=MODEL_REV)
    model = AutoModelForCausalLM.from_pretrained(MODEL, revision=MODEL_REV, dtype=dt)
    model.eval()
    t_yukle = time.time() - t0
    pad = tok.pad_token_id if tok.pad_token_id is not None else tok.eos_token_id
    param = sum(p.numel() for p in model.parameters())
    print(f"[llm0] transformers {transformers.__version__} torch {torch.__version__} dtype={a.dtype} "
          f"threads={torch.get_num_threads()} param={param} yükleme={t_yukle:.1f}s prompt_sha256={psha[:12]}")

    def kodla(st, metinler):
        out = []
        for m in metinler:
            s = tok.apply_chat_template(mesajlar(P, st, m), tokenize=False, add_generation_prompt=True)
            out.append(tok(s, add_special_tokens=False)["input_ids"])
        return out

    @torch.inference_mode()
    def puanla(ids_list, etiket_ids, ilerleme=None):
        """→ (N×K) etiket log-olasılıkları (tam sözlükte). Uzunluğa göre sıralı, sola dolgulu toplu ileri geçiş."""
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
        for k in cok:  # yedek yol: çok jetonlu etiketlerin devam jetonları (toplam log-olasılık)
            e = etiket_ids[k]
            for i in range(N):
                x = torch.tensor([ids_list[i] + e])
                lg = model(input_ids=x).logits[0]
                lp = torch.log_softmax(lg.float(), dim=-1)
                n0 = len(ids_list[i])
                S[i, k] = sum(float(lp[n0 - 1 + j, e[j]]) for j in range(len(e)))
        return S, ("ilk-jeton (tam etiket olasılığına eşit)" if not cok else "toplam log-olasılık (çok jetonlu etiket var)")

    m, alt, cik_top, yontemler = {}, {}, 0.0, {}
    adim = 0
    for si, st in enumerate(setler):
        ad = ortak.etiketler(st)
        verb = P["setler"][st]["verbalizer"]
        assert len(verb) == len(ad), f"{st}: verbalizer sayısı labels.json ile uyumsuz"
        etiket_ids = [tok.encode(v, add_special_tokens=False) for v in verb]
        assert len(set(e[0] for e in etiket_ids)) == len(etiket_ids) or any(len(e) > 1 for e in etiket_ids)
        texts, gold = ortak.degerlendirme_verisi(st, a.split, a.limit)
        ids_list = kodla(st, texts)

        def ilerleme(n, _st=st, _ofs=adim):
            ortak.progress(rd, adim=_ofs + n, set=_st, asama="cikarim")
        t1 = time.time()
        S, yontem = puanla(ids_list, etiket_ids, ilerleme)
        t_ci = time.time() - t1
        adim += len(texts)
        yontemler[st] = yontem
        pred = [int(i) for i in S.argmax(1)]
        Z = np.exp(S - S.max(1, keepdims=True)); prob = Z / Z.sum(1, keepdims=True)
        kutle = np.exp(S).sum(1)  # etiket kümesine düşen olasılık kütlesi (yönerge uyumu göstergesi)
        acc, f1m, sinif, ent, cog = ortak.metrikler(gold, pred, len(ad))
        m[f"{pre}_acc_{st}"] = acc
        m[f"{pre}_f1macro_{st}"] = f1m
        m[f"ornek_basina_ms_{st}"] = round(1000 * t_ci / max(1, len(texts)), 3)
        m[f"n_{pre}_{st}"] = len(texts)
        m[f"{pre}_cogunluk_orani_{st}"] = cog
        m[f"{pre}_tahmin_entropi_{st}"] = ent
        m[f"{pre}_etiket_kutlesi_{st}"] = float(kutle.mean())
        m[f"ort_prompt_jeton_{st}"] = float(np.mean([len(x) for x in ids_list]))
        for c, x in enumerate(sinif):
            if x == x:
                alt[f"{st}_{ad[c]}"] = x
        cik_top += t_ci
        ortak.preds_yaz(rd, st, texts, gold, pred, prob, ad)
        ortak.progress(rd, adim=adim, set=st, asama="degerlendirme", **{f"{pre}_acc": acc,
                       "val_sans_ustu": acc - ortak.SANS[st]})
        print(f"[llm0] {st}: {pre}_acc={acc:.4f} f1m={f1m:.4f} çoğunluk_tahmin={cog:.3f} entropi={ent:.3f} "
              f"etiket_kütlesi={kutle.mean():.3f} {1000*t_ci/max(1,len(texts)):.1f}ms/örnek n={len(texts)} "
              f"ort_jeton={m[f'ort_prompt_jeton_{st}']:.0f} [{yontem}]")
        if si == 0 and a.determinizm_n > 0:
            n = min(a.determinizm_n, len(ids_list))
            S1, _ = puanla(ids_list[:n], etiket_ids)
            S2, _ = puanla(ids_list[:n], etiket_ids)
            ayni = bool((S1.argmax(1) == S2.argmax(1)).all())
            fark = float(np.abs(S1 - S2).max())
            fark_ana = float(np.abs(S1 - S[:n]).max())  # farklı toplu-iş bileşimine karşı (dolgu etkisi)
            m["determinizm_ayni_tahmin"] = 1.0 if ayni else 0.0
            m["determinizm_max_fark"] = fark
            m["determinizm_max_fark_toplu_bilesim"] = fark_ana
            m["determinizm_ayni_tahmin_ana_kosu"] = 1.0 if bool((S1.argmax(1) == S[:n].argmax(1)).all()) else 0.0
            print(f"[llm0] determinizm ({st}, n={n}): aynı tahmin={ayni} max|Δlogp|={fark:.2e} "
                  f"(ana koşuya karşı {fark_ana:.2e})")
    if pre == "val":
        ortak.ortalama_ekle(m, setler)
    else:
        m["test_acc_ort"] = sum(m[f"test_acc_{s}"] for s in setler) / len(setler)
        m["test_f1macro_ort"] = sum(m[f"test_f1macro_{s}"] for s in setler) / len(setler)
    m["egitim_sure_sn"] = 0.0
    m["model_yukleme_sn"] = round(t_yukle, 2)
    m["cikarim_sure_sn"] = round(cik_top, 2)
    m["param_sayisi"] = int(param)
    m["seed"] = a.seed
    m["cihaz"] = ortak.CIHAZ
    m["dtype"] = a.dtype
    m["model_rev"] = MODEL_REV
    m["prompt_surum"] = P.get("surum", "v1")
    m["prompt_sha256"] = psha
    m["puanlama"] = "; ".join(f"{k}: {v}" for k, v in yontemler.items())
    m["alt_grup"] = alt
    ortak.atomik_json(rd / "metrics.json", m)
    print(f"[llm0] {pre}_acc_ort={m[pre + '_acc_ort']:.4f} → {rd / 'metrics.json'}")


if __name__ == "__main__":
    main()
