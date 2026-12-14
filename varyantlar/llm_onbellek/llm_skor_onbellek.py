# -*- coding: utf-8 -*-
"""llm_skor_onbellek.py — ALT-1: ham LLM0 etiket log-olasılık önbelleği (H01/H02/H03 önkoşulu).

Puanlama yolu scripts/llm_zeroshot.py ile BİREBİR aynıdır: aynı MODEL/MODEL_REV ve prompt_v1 (mesajlar() oradan
içe aktarılır), sohbet şablonu + add_generation_prompt, uzunluğa göre sıralı, sola dolgulu batch 8, açık position_ids,
logits_to_keep=1, fp32, tam sözlükte log_softmax, 4 thread. llm_zeroshot.py içindeki puanla() bir iç fonksiyon
olduğundan içe aktarılamaz; satır satır kopyalanmıştır (tek fark: batch parametre olarak alınır). Rakip/köprü
betikleri DEĞİŞTİRİLMEZ. Val her set için TEK çağrıda (dosya sırası, tam küme) puanlanır → ebeveynle aynı toplu-iş
bileşimi → bit-bit aynı skor beklenir.

Çıktı (float64, N×K, YUVARLAMA YOK):
  <onbellek>/logp_<set>_val.npy, idx_<set>_val.npy           val (tam: 500/301/500/500)
  <onbellek>/logp_<set>_u2000.npy, idx_<set>_u2000.npy       unlabeled_2000 (etiketsiz; *_gold açılmaz)
  <onbellek>/logp_<set>_icerikserbest.npy                     3×K ("N/A", "", "[MASK]"; Zhao 2021)
  <onbellek>/logp_agnews_negkontrol_sst2.npy (+idx)           AG prompt'u ile SST-2 U bloğu 0 (H01 kartı denetim (e))
  <onbellek>/onbellek_<set>.json                               set manifesti (sha256, süreler, ebeveyn uyumu)
  {RUN_DIR}/metrics.json, preds_<set>.jsonl (ham logp tam hassasiyet), onbellek_ozet.json

Kendi kendini denetler: val argmax'ı baseline_llm0 (aşama 3) preds ile uyuşma oranı + |Δp| → metrics
(val_argmax_ebeveyn_uyum_<set>, val_prob_maxfark_ebeveyn_<set>); kart eşiği ≥ 0.995.

Kullanım:
  $PY varyantlar/llm_onbellek/llm_skor_onbellek.py --out {RUN_DIR} [--limit-val 20 --limit-u 20] [--onbellek DIR] [--devam]
  limit yoksa önbellek = WS/onbellek/llm0 (kalıcı); limit varsa {RUN_DIR}/onbellek (geçici).
"""
import argparse
import hashlib
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ortak_onbellek as oo  # noqa: E402
from ortak_onbellek import ortak  # noqa: E402

ortak.ortam_varsayilanlari()
import llm_zeroshot as lz  # noqa: E402  (yalnız MODEL, MODEL_REV, PROMPT, mesajlar)


def kaydet_atomik(yol: Path, arr):
    import numpy as np
    tmp = yol.with_name(yol.name + ".tmp.npy")
    np.save(tmp, arr)
    os.replace(tmp, yol)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--setler", default=",".join(ortak.SETLER))
    ap.add_argument("--split", default="val")
    ap.add_argument("--varyant", default="alt1_onbellek")
    ap.add_argument("--out", required=True)
    ap.add_argument("--limit-val", type=int, default=0)
    ap.add_argument("--limit-u", type=int, default=0)
    ap.add_argument("--neg-n", type=int, default=400, help="negatif kontrol yabancı U örnek sayısı (limitliyse limit-u)")
    ap.add_argument("--onbellek", default=None)
    ap.add_argument("--devam", action="store_true", help="tamamlanmış set manifesti varsa o seti yeniden puanlama")
    ap.add_argument("--batch", type=int, default=8)
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--determinizm-n", type=int, default=20)
    ap.add_argument("--ebeveyn", default=oo.EBEVEYN_LLM0)
    a = ap.parse_args()
    ortak.test_kilidi(a.split, a.varyant)
    if a.split != "val":
        raise SystemExit("HATA: ALT-1 yalnız val + unlabeled_2000 puanlar (test K5'te ayrı varyantla)")
    rd = ortak.run_dir(a.out)
    setler = [s.strip() for s in a.setler.split(",") if s.strip()]
    limitli = bool(a.limit_val or a.limit_u)
    ob = Path(a.onbellek) if a.onbellek else (rd / "onbellek" if limitli else oo.ONBELLEK_KALICI)
    ob.mkdir(parents=True, exist_ok=True)

    import numpy as np
    import torch
    import transformers
    from transformers import AutoModelForCausalLM, AutoTokenizer
    torch.set_num_threads(a.threads)
    praw = lz.PROMPT.read_bytes()
    psha = hashlib.sha256(praw).hexdigest()
    P = json.loads(praw.decode("utf-8"))
    t0 = time.time()
    tok = AutoTokenizer.from_pretrained(lz.MODEL, revision=lz.MODEL_REV)
    model = AutoModelForCausalLM.from_pretrained(lz.MODEL, revision=lz.MODEL_REV, dtype=torch.float32)
    model.eval()
    t_yukle = time.time() - t0
    pad = tok.pad_token_id if tok.pad_token_id is not None else tok.eos_token_id
    param = sum(p.numel() for p in model.parameters())
    print(f"[alt1] transformers {transformers.__version__} torch {torch.__version__} threads={torch.get_num_threads()} "
          f"yükleme={t_yukle:.1f}s prompt_sha256={psha[:12]} önbellek={ob} limit_val={a.limit_val} limit_u={a.limit_u}")

    def kodla(st, metinler):
        out = []
        for m in metinler:
            s = tok.apply_chat_template(lz.mesajlar(P, st, m), tokenize=False, add_generation_prompt=True)
            out.append(tok(s, add_special_tokens=False)["input_ids"])
        return out

    @torch.inference_mode()
    def puanla(ids_list, etiket_ids, ilerleme=None):
        """llm_zeroshot.puanla ile birebir (kopya)."""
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
        return S, ("ilk-jeton (tam etiket olasılığına eşit)" if not cok else "toplam log-olasılık (çok jetonlu etiket var)")

    ebeveyn_dir = ortak.WS / "runs" / a.ebeveyn
    m, alt, ozet = {}, {}, {}
    cik_val, cik_u, adim = 0.0, 0.0, 0
    uyum_min = 1.0
    for si, st in enumerate(setler):
        ad = ortak.etiketler(st)
        verb = P["setler"][st]["verbalizer"]
        assert len(verb) == len(ad)
        etiket_ids = [tok.encode(v, add_special_tokens=False) for v in verb]
        val_rows = ortak.jsonl_oku(ortak.DATA / st / "val.jsonl")
        vidx = oo.tabakali_indeks(val_rows, a.limit_val)
        vtexts = [val_rows[i]["text"] for i in vidx]
        t_ref, _ = ortak.degerlendirme_verisi(st, "val", a.limit_val)
        assert t_ref == vtexts, f"{st}: tabakalı indeks ortak.degerlendirme_verisi ile uyuşmuyor"
        u_rows = ortak.jsonl_oku(ortak.DATA / st / "unlabeled_2000.jsonl")
        assert len(u_rows) == oo.U_N
        uidx = oo.u_limitli_indeks(a.limit_u)
        utexts = [u_rows[i]["text"] for i in uidx]
        isler = [("val", vidx, vtexts), ("u2000", uidx, utexts),
                 ("icerikserbest", list(range(len(oo.ICERIK_SERBEST))), list(oo.ICERIK_SERBEST))]
        if st in oo.NEG_KONTROL:
            ys = oo.NEG_KONTROL[st]
            yrows = ortak.jsonl_oku(ortak.DATA / ys / "unlabeled_2000.jsonl")
            nn = min(a.neg_n, a.limit_u) if a.limit_u else a.neg_n
            yidx = [int(i) for i in oo.u_permutasyon()[:nn]]     # yabancı setin bölüntü bloğu 0'ın ilk nn'i
            isler.append((f"negkontrol_{ys}", yidx, [yrows[i]["text"] for i in yidx]))
        imza = {"model_rev": lz.MODEL_REV, "prompt_sha256": psha, "batch": a.batch, "dtype": "float32",
                "limit_val": a.limit_val, "limit_u": a.limit_u, "neg_n": a.neg_n,
                "girdi_sha256": {ad_: oo.sha256_metin_listesi(tx) for ad_, _, tx in isler}}
        man = oo.manifest_oku(ob, st)
        if a.devam and man and man.get("tamam") and man.get("imza") == imza and all(
                oo.onbellek_yol(ob, st, ad_)[0].exists() for ad_, _, _ in isler):
            print(f"[alt1] {st}: önbellekte tamam (imza aynı) → yeniden puanlanmadı (--devam)")
            sonuc = {ad_: oo.onbellek_oku(ob, st, ad_)[0] for ad_, _, _ in isler}
            sureler = man["sureler_sn"]; yontem = man["puanlama"]; devam = True
        else:
            sonuc, sureler, yontem, devam = {}, {}, None, False
            for ad_, ix, tx in isler:
                ids_list = kodla(st, tx)

                def ilerleme(n, _st=st, _ofs=adim, _ad=ad_):
                    ortak.progress(rd, adim=_ofs + n, set=_st, asama=f"puanlama_{_ad}")
                t1 = time.time()
                S, yontem = puanla(ids_list, etiket_ids, ilerleme)
                sureler[ad_] = round(time.time() - t1, 3)
                adim += len(tx)
                lp_yol, ix_yol = oo.onbellek_yol(ob, st, ad_)
                kaydet_atomik(lp_yol, S); kaydet_atomik(ix_yol, np.asarray(ix, dtype=np.int64))
                sonuc[ad_] = S
                print(f"[alt1] {st}/{ad_}: n={len(tx)} {sureler[ad_]:.1f}s ({1000*sureler[ad_]/max(1,len(tx)):.1f} ms/örnek)")
        S = sonuc["val"]
        # --- ebeveyn uyumu (kart: ≥ %99.5; H01 denetim (c): |Δp| < 1e-5) ---
        ep = ortak.jsonl_oku(ebeveyn_dir / f"preds_{st}.jsonl")
        assert len(ep) == len(val_rows) and all(ep[i]["text"] == val_rows[i]["text"] for i in range(len(val_rows))), \
            f"{st}: ebeveyn preds val dosya sırasıyla hizalı değil"
        pred = [int(i) for i in S.argmax(1)]
        prob = oo.softmax_satir(S)
        uyum = float(np.mean([pred[j] == int(ep[i]["pred"]) for j, i in enumerate(vidx)]))
        pfark = float(max(abs(prob[j, c] - float(ep[i]["skorlar"][c])) for j, i in enumerate(vidx) for c in range(len(ad))))
        uyum_min = min(uyum_min, uyum)
        gold = [int(val_rows[i]["label"]) for i in vidx]   # yalnız metrik
        acc, f1m, sinif, ent, cog = ortak.metrikler(gold, pred, len(ad))
        kutle = np.exp(S).sum(1)
        m[f"val_acc_{st}"] = acc
        m[f"onbellek_val_acc_{st}"] = acc
        m[f"val_f1macro_{st}"] = f1m
        m[f"n_val_{st}"] = len(vidx)
        m[f"n_u_{st}"] = len(uidx)
        m[f"val_cogunluk_orani_{st}"] = cog
        m[f"val_tahmin_entropi_{st}"] = ent
        m[f"val_etiket_kutlesi_{st}"] = float(kutle.mean())
        m[f"u_etiket_kutlesi_{st}"] = float(np.exp(sonuc["u2000"]).sum(1).mean())
        m[f"u_cogunluk_orani_{st}"] = float(np.bincount(sonuc["u2000"].argmax(1), minlength=len(ad)).max() / len(uidx))
        m[f"val_argmax_ebeveyn_uyum_{st}"] = uyum
        m[f"val_prob_maxfark_ebeveyn_{st}"] = pfark
        m[f"ornek_basina_ms_{st}"] = round(1000 * sureler["val"] / max(1, len(vidx)), 3)
        m[f"u_ornek_basina_ms_{st}"] = round(1000 * sureler["u2000"] / max(1, len(uidx)), 3)
        m[f"onbellekten_devam_{st}"] = 1.0 if devam else 0.0
        for c, x in enumerate(sinif):
            if x == x:
                alt[f"{st}_{ad[c]}"] = x
        cik_val += sureler["val"]; cik_u += sum(v for k, v in sureler.items() if k != "val")
        with open(rd / f"preds_{st}.jsonl", "w", encoding="utf-8") as f:
            for j, i in enumerate(vidx):
                f.write(json.dumps({"val_index": i, "text": val_rows[i]["text"], "gold": gold[j], "gold_ad": ad[gold[j]],
                                    "pred": pred[j], "pred_ad": ad[pred[j]],
                                    "skorlar": [round(float(x), 6) for x in prob[j]],
                                    "logp": [float(x) for x in S[j]]}, ensure_ascii=False) + "\n")
        dosyalar = {}
        for ad_, _, _ in isler:
            lp_yol, ix_yol = oo.onbellek_yol(ob, st, ad_)
            dosyalar[lp_yol.name] = oo.sha256_dosya(lp_yol); dosyalar[ix_yol.name] = oo.sha256_dosya(ix_yol)
        man = {"set": st, "tamam": True, "imza": imza, "sureler_sn": sureler, "puanlama": yontem,
               "etiketler": ad, "verbalizer": verb, "etiket_jeton_ids": etiket_ids,
               "n": {ad_: len(ix) for ad_, ix, _ in isler}, "dosya_sha256": dosyalar,
               "u2000_dosya_sha256": oo.sha256_dosya(ortak.DATA / st / "unlabeled_2000.jsonl"),
               "val_dosya_sha256": oo.sha256_dosya(ortak.DATA / st / "val.jsonl"),
               "val_argmax_ebeveyn_uyum": uyum, "val_prob_maxfark_ebeveyn": pfark, "ebeveyn_run": a.ebeveyn,
               "olusturan_run": rd.name, "icerik_serbest": oo.ICERIK_SERBEST,
               "neg_kontrol": oo.NEG_KONTROL.get(st)}
        ortak.atomik_json(oo.manifest_yol(ob, st), man)
        ozet[st] = man
        ortak.progress(rd, adim=adim, set=st, asama="set_bitti", val_acc=acc, val_sans_ustu=acc - ortak.SANS[st])
        print(f"[alt1] {st}: val_acc={acc:.4f} ebeveyn_uyum={uyum:.4f} max|Δp|={pfark:.2e} kütle={kutle.mean():.4f} "
              f"val {m[f'ornek_basina_ms_{st}']:.0f} ms/örn · U {m[f'u_ornek_basina_ms_{st}']:.0f} ms/örn")
        if si == 0 and a.determinizm_n > 0:
            n = min(a.determinizm_n, len(vtexts))
            ids_n = kodla(st, vtexts[:n])
            S1, _ = puanla(ids_n, etiket_ids); S2, _ = puanla(ids_n, etiket_ids)
            m["determinizm_ayni_tahmin"] = 1.0 if bool((S1.argmax(1) == S2.argmax(1)).all()) else 0.0
            m["determinizm_max_fark"] = float(np.abs(S1 - S2).max())
            m["determinizm_max_fark_toplu_bilesim"] = float(np.abs(S1 - S[:n]).max())
    ortak.ortalama_ekle(m, setler)
    m["onbellek_val_acc_ort"] = m["val_acc_ort"]
    m["val_argmax_ebeveyn_uyum_min"] = uyum_min
    m["onbellek_uyum_esigi_gecti"] = 1.0 if uyum_min >= 0.995 else 0.0
    m["egitim_sure_sn"] = 0.0
    m["model_yukleme_sn"] = round(t_yukle, 2)
    m["cikarim_sure_sn"] = round(cik_val, 2)
    m["u_puanlama_sure_sn"] = round(cik_u, 2)
    m["param_sayisi"] = int(param)
    m["seed"] = a.seed
    m["cihaz"] = ortak.CIHAZ
    m["dtype"] = "float32"
    m["model_rev"] = lz.MODEL_REV
    m["prompt_sha256"] = psha
    m["onbellek_dizin"] = str(ob)
    m["ebeveyn_run"] = a.ebeveyn
    m["alt_grup"] = alt
    ortak.atomik_json(rd / "onbellek_ozet.json", ozet)
    ortak.atomik_json(rd / "metrics.json", m)
    print(f"[alt1] val_acc_ort={m['val_acc_ort']:.4f} uyum_min={uyum_min:.4f} → {rd / 'metrics.json'}")
    if uyum_min < 0.995:
        print("[alt1] UYARI: önbellek val argmax'ı ebeveynle < %99.5 uyuşuyor → H01 öldürme (iii): DUR (altyapı arızası)")


if __name__ == "__main__":
    main()
