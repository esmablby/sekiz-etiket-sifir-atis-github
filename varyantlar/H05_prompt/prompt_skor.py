# -*- coding: utf-8 -*-
"""prompt_skor.py — H05 (H05_prompt_v{2..5}): ALT-1 puanlama yolunu BAŞKA bir dondurulmuş prompt'la koşturan ince sarmalayıcı.

Puanlama çekirdeği KOPYALANMAZ: varyantlar/llm_onbellek/llm_skor_onbellek.main() olduğu gibi çağrılır (model/rev, sohbet
şablonu + add_generation_prompt, uzunluğa göre sıralı sola dolgulu batch 8, açık position_ids, logits_to_keep=1, fp32,
tam sözlük log_softmax, 4 thread, çok-jetonlu etiketlerde toplam log-olasılık yedek yolu). Yalnız şu dört nokta yamalanır:
  1. llm_zeroshot.PROMPT  → --prompt dosyası (sha256 --sha ile assert edilir)
  2. llm_zeroshot.mesajlar → şablon alanları {talimat, etiket_listesi, etiket_aciklama, metin, soru, soru5}; system=null
     ise sistem mesajı verilmez (Qwen sohbet şablonunun varsayılan sistem mesajı devreye girer; H05 v3 beyanı).
     etiket_listesi v1 kuralıyla: ", ".join(verbalizer).
  3. U alt kümesi → U0[:n] = RandomState(1234).permutation(2000) blok 0'ın ilk n'i (H05 kartı; tam koşumda n=100);
     önbellek dosya adı 'u2000' → 'u<n>' (içerik yalnız U0[:n]).
  4. AG negatif kontrolü (H01'e özgü) kapatılır.
Scripts/ ve rakip kodu DEĞİŞMEZ. Önbellek dizini her zaman açıkça verilir (WS/onbellek/llm0 ASLA yazılmaz).

Sonra (model çağrısı yok) metrics.json'a H05 anahtarları eklenir: kalibre (H01 tahmin edicisi, log-ortalama ofset, önsel
U0[:n]) `kal_val_acc_<set>`, ham/kalibre ECE-10 ve TV, sınıf recall'u, A1 içerik-serbest kalibrasyon, A2 uzunlukla normalize
log-olasılık, ort. prompt jeton sayısı, G1 (v1 yolu için önbellekle argmax uyumu ve maks |Δlogp|), G2 (min etiket kütlesi),
G3 (determinizm_max_fark, ALT-1 yolundan). val_acc_<set> = HAM (ebeveyn baseline_llm0 ile aynı anlam).

Kullanım:
  $PY varyantlar/H05_prompt/prompt_skor.py --prompt varyantlar/H05_prompt/prompt_v2.json --sha <hex> --varyant H05_prompt_v2
      --u-n 100 --onbellek WS/onbellek/llm0_p2 --out {RUN_DIR} [--limit-val 20]
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

VAR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(VAR / "llm_onbellek"))
import ortak_onbellek as oo  # noqa: E402
from ortak_onbellek import ortak  # noqa: E402

ortak.ortam_varsayilanlari()
import llm_zeroshot as lz  # noqa: E402
import llm_skor_onbellek as lso  # noqa: E402

V1_SHA = hashlib.sha256(lz.PROMPT.read_bytes()).hexdigest()


def mesajlar(P, st, metin):
    s = P["setler"][st]
    u = P["kullanici_sablonu"].format(talimat=s.get("talimat", ""), etiket_listesi=", ".join(s["verbalizer"]),
                                      etiket_aciklama=s.get("etiket_aciklama", ""), metin=metin,
                                      soru=s.get("soru", ""), soru5=s.get("soru5", ""))
    msj = [] if P.get("system") is None else [{"role": "system", "content": P["system"]}]
    return msj + [{"role": "user", "content": u}]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--prompt", required=True)
    ap.add_argument("--sha", required=True, help="dondurulmuş prompt sha256 (beklenti dosyasındaki)")
    ap.add_argument("--varyant", required=True)
    ap.add_argument("--u-n", type=int, default=100)
    ap.add_argument("--onbellek", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--limit-val", type=int, default=0)
    ap.add_argument("--setler", default=",".join(ortak.SETLER))
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--split", default="val")
    ap.add_argument("--g2-teshis", default=None, help="G2 düşük etiket kütlesi koşumdan önce teşhis edildiyse kısa not")
    a = ap.parse_args()
    ortak.test_kilidi(a.split, a.varyant)
    if a.split != "val":
        raise SystemExit("HATA: K4'te yalnız val")
    ppath = Path(a.prompt).resolve()
    sha = hashlib.sha256(ppath.read_bytes()).hexdigest()
    if sha != a.sha:
        raise SystemExit(f"HATA: prompt sha256 uyuşmuyor ({sha} ≠ {a.sha}) — şablon dondurulduktan sonra değişmiş")
    ob = Path(a.onbellek).resolve()
    if ob == oo.ONBELLEK_KALICI.resolve():
        raise SystemExit("HATA: WS/onbellek/llm0 (v1 kalıcı önbelleği) üzerine yazılamaz")
    if not (0 < a.u_n <= oo.U_BLOK):
        raise SystemExit("HATA: --u-n 1..400")
    # ---- yamalar ----
    lz.PROMPT = ppath
    lz.mesajlar = mesajlar
    U0 = oo.u_alt_kume(0)[: a.u_n]
    oo.u_limitli_indeks = lambda limit: list(U0)
    _yol = oo.onbellek_yol
    oo.onbellek_yol = lambda d, st, ad: _yol(d, st, f"u{a.u_n}" if ad == "u2000" else ad)
    oo.NEG_KONTROL = {}
    sys.argv = [sys.argv[0], "--seed", str(a.seed), "--setler", a.setler, "--split", "val", "--varyant", a.varyant,
                "--out", a.out, "--limit-val", str(a.limit_val), "--limit-u", str(a.u_n), "--onbellek", str(ob)]
    lso.main()                                 # ALT-1 puanlama yolu (değiştirilmeden)
    # ---- son-işlem (model çağrısı yok) ----
    import numpy as np
    rd = ortak.run_dir(a.out)
    m = json.loads((rd / "metrics.json").read_text(encoding="utf-8"))
    P = json.loads(ppath.read_bytes().decode("utf-8"))
    setler = [s.strip() for s in a.setler.split(",") if s.strip()]
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained(lz.MODEL, revision=lz.MODEL_REV)
    g1_uyum, g1_dlp, kutle_min = [], [], 1.0
    kal_ort, cf_ort, ln_ort = [], [], []
    alt_kal = {}
    for st in setler:
        man = oo.manifest_oku(ob, st)
        ad = man["etiketler"]; K = len(ad)
        S, iv = oo.onbellek_oku(ob, st, "val")
        Su, iu = oo.onbellek_oku(ob, st, "u2000")      # → u<n> dosyası (yama)
        Scf, _ = oo.onbellek_oku(ob, st, "icerikserbest")
        assert [int(x) for x in iu] == list(U0), f"{st}: U indeksleri U0[:{a.u_n}] değil"
        iv = [int(x) for x in iv]
        val_rows = ortak.jsonl_oku(ortak.DATA / st / "val.jsonl")
        b = Su.mean(0)
        Sk = S - b
        pred_h = S.argmax(1); pred_k = Sk.argmax(1)
        pred_cf = (S - Scf.mean(0)).argmax(1)
        uz = np.array([len(e) for e in man["etiket_jeton_ids"]], dtype=np.float64)
        Sn = S / uz
        pred_ln = Sn.argmax(1); pred_lnk = (Sn - (Su / uz).mean(0)).argmax(1)
        # ort. prompt jeton sayısı (yalnız jetonlaştırma)
        nj = [len(tok(tok.apply_chat_template(mesajlar(P, st, val_rows[i]["text"]), tokenize=False,
                                              add_generation_prompt=True), add_special_tokens=False)["input_ids"]) for i in iv]
        m[f"ort_prompt_jeton_{st}"] = float(np.mean(nj))
        m[f"etiket_jeton_uzunluk_max_{st}"] = int(uz.max())
        # G1: v1 yolu ise kalıcı v1 önbelleğiyle karşılaştır
        if sha == V1_SHA:
            S1, i1 = oo.onbellek_oku(oo.ONBELLEK_KALICI, st, "val")
            pos = {int(v): j for j, v in enumerate(i1)}
            R = S1[[pos[i] for i in iv]]
            m[f"g1_argmax_uyum_{st}"] = float((R.argmax(1) == pred_h).mean())
            m[f"g1_max_dlogp_{st}"] = float(np.abs(R - S).max())
            g1_uyum.append(m[f"g1_argmax_uyum_{st}"]); g1_dlp.append(m[f"g1_max_dlogp_{st}"])
        kutle_min = min(kutle_min, float(np.exp(S).sum(1).mean()))
        # METRİK (gold yalnız burada)
        gold = [int(val_rows[i]["label"]) for i in iv]
        ak, fk, sinif_k, entk, cogk = ortak.metrikler(gold, [int(x) for x in pred_k], K)
        m[f"kal_val_acc_{st}"] = ak
        m[f"kal_val_f1macro_{st}"] = fk
        m[f"kal_val_cogunluk_orani_{st}"] = cogk
        m[f"val_ece_ham_{st}"] = oo.ece10(oo.softmax_satir(S), gold)
        m[f"val_ece_kal_{st}"] = oo.ece10(oo.softmax_satir(Sk), gold)
        m[f"val_tv_ham_{st}"] = oo.tv_mesafe(list(pred_h), gold, K)
        m[f"val_tv_kal_{st}"] = oo.tv_mesafe(list(pred_k), gold, K)
        m[f"abl_icerikserbest_val_acc_{st}"] = ortak.metrikler(gold, [int(x) for x in pred_cf], K)[0]
        m[f"abl_uzunluk_norm_val_acc_{st}"] = ortak.metrikler(gold, [int(x) for x in pred_ln], K)[0]
        m[f"abl_uzunluk_norm_kal_val_acc_{st}"] = ortak.metrikler(gold, [int(x) for x in pred_lnk], K)[0]
        m[f"kal_onsel_n_{st}"] = len(iu)
        for c in range(K):
            m[f"kal_onsel_{st}_{c}"] = float(b[c])
            if sinif_k[c] == sinif_k[c]:
                alt_kal[f"{st}_{ad[c]}"] = sinif_k[c]
        kal_ort.append(ak); cf_ort.append(m[f"abl_icerikserbest_val_acc_{st}"]); ln_ort.append(m[f"abl_uzunluk_norm_val_acc_{st}"])
        print(f"[H05 {a.varyant}] {st}: ham {m[f'val_acc_{st}']:.4f} kal {ak:.4f} cf {cf_ort[-1]:.4f} ln {ln_ort[-1]:.4f} "
              f"kütle {m[f'val_etiket_kutlesi_{st}']:.3f} çoğunluk {m[f'val_cogunluk_orani_{st}']:.3f} jeton {m[f'ort_prompt_jeton_{st}']:.0f} "
              f"etiket_jeton_max {int(uz.max())}" + (f" G1 uyum {m[f'g1_argmax_uyum_{st}']:.3f} max|Δlogp| {m[f'g1_max_dlogp_{st}']:.1e}" if sha == V1_SHA else ""))
    n = len(setler)
    m["h05_ham_val_acc_ort"] = m["val_acc_ort"]
    m["kal_val_acc_ort"] = sum(kal_ort) / n
    m["h05_kal_val_acc_ort"] = m["kal_val_acc_ort"]
    m["abl_icerikserbest_val_acc_ort"] = sum(cf_ort) / n
    m["abl_uzunluk_norm_val_acc_ort"] = sum(ln_ort) / n
    m["g2_min_etiket_kutlesi"] = kutle_min
    # G2: kütle < 0.50 → DUR/teşhis; teşhisi koşumdan ÖNCE yapılmış (sonuclar/h05-duman.md) şablon raporda kalır (kart G2)
    m["g2_teshis_notu"] = a.g2_teshis or ""
    m["g2_acik"] = int(kutle_min < 0.50 and not a.g2_teshis)
    if g1_uyum:
        m["g1_argmax_uyum_min"] = min(g1_uyum)
        m["g1_max_dlogp"] = max(g1_dlp)
    m["prompt_dosya"] = str(ppath.relative_to(ortak.WS))
    m["prompt_surum"] = P.get("surum")
    m["prompt_sha_dogrulandi"] = 1
    m["u_onsel"] = f"U0[:{a.u_n}] (RandomState(1234).permutation(2000) blok 0)"
    m["alt_grup_kal"] = alt_kal
    ortak.atomik_json(rd / "metrics.json", m)
    print(f"[H05 {a.varyant}] val_acc_ort ham {m['val_acc_ort']:.4f} kal {m['kal_val_acc_ort']:.4f} "
          f"min kütle {kutle_min:.3f} det {m.get('determinizm_max_fark', float('nan')):.1e}"
          + (f" G1 uyum_min {m['g1_argmax_uyum_min']:.3f} max|Δlogp| {m['g1_max_dlogp']:.1e}" if g1_uyum else ""))


if __name__ == "__main__":
    main()
