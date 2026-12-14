# -*- coding: utf-8 -*-
"""kalibre.py — H01 (H01_llm_kalib_u400): LLM0 sınıf-önsel kalibrasyonu, log uzayında, önsel U_k'den (gold yok).

Ebeveyn: baseline_llm0 (20261018-052349_baseline_llm0_s0). Tek diff: karar kuralı argmax_c s_c(x) →
argmax_c [s_c(x) − b_c], b_c = ortalama_{u∈U_k} s_c(u). s = ALT-1 önbelleğindeki ham float64 etiket log-olasılığı.
"Seed" k = U'nun sabit 5'li ayrık bölüntüsündeki k. blok (RandomState(1234).permutation(2000) → 5 × 400).
Model çağrısı YOK; yalnız önbellek son-işlemi (< 1 dk).

Gold kullanımı: val.jsonl 'label' alanı YALNIZ tahminler üretildikten sonra metrik için okunur; unlabeled_2000'in
gold dosyası hiç açılmaz (statik: bu dosyada '_gold' dizgesi yalnız denetim sayacında geçer; çalışma-anı: audit
hook ile açılan data/ dosyaları dosya_erisim.json'a yazılır, metrics: denetim_gold_dosya_erisim = 0).

Ön-kayıtlı denetim/ablasyon alanları (kart İNCELE protokolü (a)-(e), ablasyon A1-A4; seçim için KULLANILMAZ):
  denetim_* (a, b, c), abl_icerikserbest_* (d / A2), abl_negkontrol_* (e / A4), abl_aritmetik_* (A1), abl_u<n>_* (A3).

Kullanım:
  $PY varyantlar/H01_llm_kalib/kalibre.py --alt-kume k --out {RUN_DIR} [--onbellek DIR] [--limit 20]
"""
import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "llm_onbellek"))
import ortak_onbellek as oo  # noqa: E402
from ortak_onbellek import ortak  # noqa: E402

ortak.ortam_varsayilanlari()
ERISIM = oo.DosyaErisimGunlugu()      # ilk iş: data/ dosya erişimlerini kaydet


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--alt-kume", type=int, required=True, help="H01 'seed' k ∈ {0..4}")
    ap.add_argument("--seed", type=int, default=None, help="--alt-kume ile aynı olmalı (kuyruk uyumu)")
    ap.add_argument("--setler", default=",".join(ortak.SETLER))
    ap.add_argument("--split", default="val")
    ap.add_argument("--varyant", default="H01_llm_kalib_u400")
    ap.add_argument("--out", required=True)
    ap.add_argument("--onbellek", default=str(oo.ONBELLEK_KALICI))
    ap.add_argument("--limit", type=int, default=0, help="val tabakalı alt küme (duman); önbellekte olmalı")
    a = ap.parse_args()
    ortak.test_kilidi(a.split, a.varyant)
    if a.split != "val":
        raise SystemExit("HATA: K4'te yalnız val")
    if a.seed is not None and a.seed != a.alt_kume:
        raise SystemExit("HATA: --seed ile --alt-kume farklı")
    k = a.alt_kume
    rd = ortak.run_dir(a.out)
    setler = [s.strip() for s in a.setler.split(",") if s.strip()]
    ob = Path(a.onbellek)
    import numpy as np
    t0 = time.time()
    dm = oo.data_manifest()
    Uk = set(oo.u_alt_kume(k))
    m, alt, preds_tum = {}, {}, {}
    ek_cikarim, val_cikarim = 0.0, 0.0
    abl_u = {n: [] for n in (10, 50, 100, 400, 2000)}
    for st in setler:
        man = oo.manifest_oku(ob, st)
        if not (man and man.get("tamam")):
            raise SystemExit(f"HATA: {st} önbelleği eksik/yarım: {ob}")
        # önbellek bütünlüğü (sha) — ALT-1 manifestine karşı
        for fn, h in man["dosya_sha256"].items():
            assert oo.sha256_dosya(ob / fn) == h, f"{st}: önbellek dosyası değişmiş: {fn}"
        ad = man["etiketler"]; K = len(ad)
        Sv, iv = oo.onbellek_oku(ob, st, "val")
        Su, iu = oo.onbellek_oku(ob, st, "u2000")
        Scf, _ = oo.onbellek_oku(ob, st, "icerikserbest")
        iv = [int(x) for x in iv]; iu = [int(x) for x in iu]
        # değerlendirme satırları: --limit verilmişse tabakalı alt küme ∩ önbellek
        val_rows = ortak.jsonl_oku(ortak.DATA / st / "val.jsonl")
        hedef = oo.tabakali_indeks(val_rows, a.limit)
        pos = {v: j for j, v in enumerate(iv)}
        eksik = [i for i in hedef if i not in pos]
        if eksik:
            raise SystemExit(f"HATA: {st}: istenen val örneklerinin {len(eksik)} tanesi önbellekte yok")
        sec = [pos[i] for i in hedef]
        S = Sv[sec]
        # --- önsel: U_k ∩ önbellek ---
        uk_sira = [i for i in oo.u_alt_kume(k)]                    # bölüntü sırası (A3 için ilk-n)
        upos = {u: j for j, u in enumerate(iu)}
        uk_satir = [upos[u] for u in uk_sira if u in upos]
        if not uk_satir:
            raise SystemExit(f"HATA: {st}: U_{k} önbellekte hiç yok")
        b = Su[uk_satir].mean(0)                                   # float64 log-ortalama
        Sk = S - b
        pred = [int(i) for i in Sk.argmax(1)]
        pred_ham = [int(i) for i in S.argmax(1)]
        prob_k = oo.softmax_satir(Sk); prob_ham = oo.softmax_satir(S)
        # ablasyon/denetim tahminleri (önceden tanımlı; seçimde kullanılmaz)
        pred_cf = [int(i) for i in (S - Scf.mean(0)).argmax(1)]               # (d)/A2 içerik-serbest
        pbar = oo.softmax_satir(Su[uk_satir]).mean(0)                          # A1 aritmetik (Zhao/BC: diag(p̄)^-1)
        pred_ar = [int(i) for i in (prob_ham / pbar).argmax(1)]
        pred_neg = None
        if st in oo.NEG_KONTROL:
            ys = oo.NEG_KONTROL[st]
            Sn, _ = oo.onbellek_oku(ob, st, f"negkontrol_{ys}")
            pred_neg = [int(i) for i in (S - Sn.mean(0)).argmax(1)]           # (e)/A4 alan-dışı önsel
        abl_preds = {}
        for n in abl_u:
            if n == 2000:
                rows_n = list(range(len(iu)))
            else:
                rows_n = uk_satir[:n]
            abl_preds[n] = [int(i) for i in (S - Su[rows_n].mean(0)).argmax(1)]
        # 5 alt küme arası önsel std'si (kestirim gürültüsü)
        bs = []
        for kk in range(5):
            r_ = [upos[u] for u in oo.u_alt_kume(kk) if u in upos]
            if r_:
                bs.append(Su[r_].mean(0))
        b_std = float(np.std(np.stack(bs), axis=0).max()) if len(bs) > 1 else float("nan")
        # --- METRİK: gold yalnız burada okunur ---
        gold = [int(val_rows[i]["label"]) for i in hedef]
        acc, f1m, sinif, ent, cog = ortak.metrikler(gold, pred, K)
        acc_ham = ortak.metrikler(gold, pred_ham, K)[0]
        m[f"val_acc_{st}"] = acc
        m[f"h01_val_acc_{st}"] = acc
        m[f"val_f1macro_{st}"] = f1m
        m[f"val_acc_ham_{st}"] = acc_ham
        m[f"h01_delta_{st}"] = acc - acc_ham
        m[f"n_val_{st}"] = len(hedef)
        m[f"val_cogunluk_orani_{st}"] = cog
        m[f"val_tahmin_entropi_{st}"] = ent
        m[f"val_ece_{st}"] = oo.ece10(prob_k, gold)
        m[f"val_ece_ham_{st}"] = oo.ece10(prob_ham, gold)
        m[f"val_tv_{st}"] = oo.tv_mesafe(pred, gold, K)
        m[f"val_tv_ham_{st}"] = oo.tv_mesafe(pred_ham, gold, K)
        for c in range(K):
            m[f"kalib_onsel_{st}_{c}"] = float(b[c])
        m[f"kalib_onsel_n_{st}"] = len(uk_satir)
        m[f"kalib_onsel_std5_{st}"] = b_std
        m[f"ornek_basina_ms_{st}"] = float(1000 * man["sureler_sn"]["val"] / max(1, man["n"]["val"]))
        u_ms = man["sureler_sn"]["u2000"] / max(1, man["n"]["u2000"])
        ek_cikarim += oo.U_BLOK * u_ms
        val_cikarim += man["sureler_sn"]["val"]
        m[f"abl_icerikserbest_val_acc_{st}"] = ortak.metrikler(gold, pred_cf, K)[0]
        m[f"abl_aritmetik_val_acc_{st}"] = ortak.metrikler(gold, pred_ar, K)[0]
        for n, pp in abl_preds.items():
            m[f"abl_u{n}_val_acc_{st}"] = ortak.metrikler(gold, pp, K)[0]
            abl_u[n].append(m[f"abl_u{n}_val_acc_{st}"])
        if pred_neg is not None:
            m[f"abl_negkontrol_val_acc_{st}"] = ortak.metrikler(gold, pred_neg, K)[0]
            m[f"abl_negkontrol_delta_{st}"] = m[f"abl_negkontrol_val_acc_{st}"] - acc_ham
            m[f"abl_negkontrol_kaynak_{st}"] = oo.NEG_KONTROL[st]
        # denetimler (b), (c)
        u_rows = ortak.jsonl_oku(ortak.DATA / st / "unlabeled_2000.jsonl")
        vset = {oo.norm(r["text"]) for r in val_rows}
        m[f"denetim_u_kesisim_val_{st}"] = sum(1 for r in u_rows if oo.norm(r["text"]) in vset)
        m[f"denetim_u_kesisim_test_manifest_{st}"] = dm["setler"][st]["sizinti"]["son_durum"]["unlabeled∩test"]
        m[f"denetim_onbellek_ebeveyn_uyum_{st}"] = man["val_argmax_ebeveyn_uyum"]
        m[f"denetim_onbellek_ebeveyn_maxdp_{st}"] = man["val_prob_maxfark_ebeveyn"]
        for c, x in enumerate(sinif):
            if x == x:
                alt[f"{st}_{ad[c]}"] = x
        with open(rd / f"preds_{st}.jsonl", "w", encoding="utf-8") as f:
            for j, i in enumerate(hedef):
                f.write(json.dumps({"val_index": i, "text": val_rows[i]["text"], "gold": gold[j], "gold_ad": ad[gold[j]],
                                    "pred": pred[j], "pred_ad": ad[pred[j]], "pred_ham": pred_ham[j],
                                    "skorlar": [round(float(x), 6) for x in prob_k[j]],
                                    "logp": [float(x) for x in S[j]], "logp_kalibre": [float(x) for x in Sk[j]]},
                                   ensure_ascii=False) + "\n")
        ortak.progress(rd, adim=len(m), set=st, asama="degerlendirme", val_acc=acc, val_sans_ustu=acc - ortak.SANS[st])
        print(f"[H01 k={k}] {st}: acc {acc_ham:.4f} → {acc:.4f} (Δ {100*(acc-acc_ham):+.1f}) f1m={f1m:.4f} "
              f"çoğunluk={cog:.3f} TV {m[f'val_tv_ham_{st}']:.3f}→{m[f'val_tv_{st}']:.3f} n_U={len(uk_satir)} "
              f"cf={m[f'abl_icerikserbest_val_acc_{st}']:.3f} ar={m[f'abl_aritmetik_val_acc_{st}']:.3f}"
              + (f" neg={m[f'abl_negkontrol_val_acc_{st}']:.3f}" if pred_neg is not None else ""))
    ortak.ortalama_ekle(m, setler)
    m["h01_val_acc_ort"] = m["val_acc_ort"]
    m["val_acc_ham_ort"] = sum(m[f"val_acc_ham_{s}"] for s in setler) / len(setler)
    m["h01_delta_ort"] = m["val_acc_ort"] - m["val_acc_ham_ort"]
    m["abl_icerikserbest_val_acc_ort"] = sum(m[f"abl_icerikserbest_val_acc_{s}"] for s in setler) / len(setler)
    m["abl_aritmetik_val_acc_ort"] = sum(m[f"abl_aritmetik_val_acc_{s}"] for s in setler) / len(setler)
    for n, v in abl_u.items():
        m[f"abl_u{n}_val_acc_ort"] = sum(v) / len(v)
    m["alt_kume"] = k
    m["seed"] = k
    m["egitim_sure_sn"] = 0.0
    m["cikarim_sure_sn"] = round(val_cikarim, 2)            # = ALT-1 val puanlama süresi (değişmez)
    m["kalib_ek_cikarim_sn"] = round(ek_cikarim, 2)          # U_k puanlaması (400 × set ms)
    m["son_islem_sure_sn"] = round(time.time() - t0, 2)
    m["param_sayisi"] = 1543714304
    m["cihaz"] = ortak.CIHAZ
    m["onbellek_dizin"] = str(ob)
    m["denetim_gold_dosya_erisim"] = ERISIM.gold_sayisi()
    m["denetim_test_dosya_erisim"] = ERISIM.test_sayisi()
    m["alt_grup"] = alt
    ortak.atomik_json(rd / "dosya_erisim.json", {"acilan_data_dosyalari": ERISIM.acilan})
    ortak.atomik_json(rd / "metrics.json", m)
    print(f"[H01 k={k}] val_acc_ort {m['val_acc_ham_ort']:.4f} → {m['val_acc_ort']:.4f} (Δ {100*m['h01_delta_ort']:+.2f}) "
          f"gold_erişim={m['denetim_gold_dosya_erisim']} test_erişim={m['denetim_test_dosya_erisim']} → {rd / 'metrics.json'}")


if __name__ == "__main__":
    main()
