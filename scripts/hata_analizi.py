# -*- coding: utf-8 -*-
"""hata_analizi.py — K3.5 hata analizi (deney-tahlilci, mod 1).

Girdi: YALNIZ config.json'da "asama": 3 olan runs/* klasörleri (baseline_setfit s0–4, baseline_llm0 s0)
       veya --runs ile verilen klasörler (K5'te kazanan için aynı betik: --a-varyant/--b-varyant).
Çıktı: sonuclar/hata-kirilim.csv (uzun biçim) + stdout özet (hata-analizi.md bu çıktıdan yazılır).
TEST'E DOKUNMAZ: yalnız preds_<set>.jsonl (val) ve data/<set>/fewshot_8_seed*.jsonl, val.jsonl okunur.

Kullanım:
  $PY scripts/hata_analizi.py [--asama 3] [--a-varyant baseline_setfit] [--b-varyant baseline_llm0]
"""
import argparse
import csv
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

import numpy as np

WS = Path(__file__).resolve().parent.parent
SETLER = ["sst2", "cr", "trec", "agnews"]
SATIRLAR = []


def jl(p):
    with open(p, encoding="utf-8") as f:
        return [json.loads(x) for x in f if x.strip()]


def yaz(set_, kirilim, grup, metrik, a_ort=None, a_std=None, b=None, n=None, not_=""):
    def r(x):
        return "" if x is None or (isinstance(x, float) and math.isnan(x)) else (round(float(x), 4) if isinstance(x, (float, np.floating)) else x)
    SATIRLAR.append({"set": set_, "kirilim": kirilim, "grup": grup, "metrik": metrik,
                     "setfit_ort": r(a_ort), "setfit_std": r(a_std), "llm": r(b), "n": r(n), "not": not_})


def ms(xs):
    xs = np.asarray(xs, dtype=float)
    return float(np.nanmean(xs)), float(np.nanstd(xs, ddof=1)) if len(xs) > 1 else 0.0


def ece(conf, dogru, nbin=10):
    conf, dogru = np.asarray(conf), np.asarray(dogru, dtype=float)
    kenar = np.linspace(0, 1, nbin + 1)
    e = 0.0
    for i in range(nbin):
        m = (conf > kenar[i]) & (conf <= kenar[i + 1]) if i else (conf >= 0) & (conf <= kenar[1])
        if m.any():
            e += m.mean() * abs(dogru[m].mean() - conf[m].mean())
    return e


def nkel(t):
    return len(t.split())


def kosumlar(asama, varyant):
    out = []
    for d in sorted((WS / "runs").iterdir()):
        c = d / "config.json"
        if not d.is_dir() or not c.exists() or not (d / ".done").exists():
            continue
        cfg = json.loads(c.read_text(encoding="utf-8"))
        if cfg.get("asama") != asama or cfg.get("varyant") != varyant:
            continue
        done = json.loads((d / ".done").read_text(encoding="utf-8"))
        if done.get("rc") != 0:
            continue
        out.append((int(cfg["seed"]), d, done["metrics"]))
    return sorted(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--asama", type=int, default=3)
    ap.add_argument("--a-varyant", default="baseline_setfit")
    ap.add_argument("--b-varyant", default="baseline_llm0")
    ap.add_argument("--csv", default=str(WS / "sonuclar" / "hata-kirilim.csv"))
    a = ap.parse_args()
    A = kosumlar(a.asama, a.a_varyant)
    B = kosumlar(a.asama, a.b_varyant)
    print(f"A ({a.a_varyant}): {[ (s, d.name) for s, d, _ in A]}")
    print(f"B ({a.b_varyant}): {[ (s, d.name) for s, d, _ in B]}")
    assert len(A) >= 3 and len(B) == 1, "beklenen: >=3 SetFit seed, 1 LLM koşumu"
    Bm = B[0][2]

    for st in SETLER:
        ad = json.loads((WS / "data" / st / "labels.json").read_text(encoding="utf-8"))
        ad = [ad[str(i)] for i in range(len(ad))]
        K = len(ad)
        PA = [jl(d / f"preds_{st}.jsonl") for _, d, _ in A]
        PB = jl(B[0][1] / f"preds_{st}.jsonl")
        texts = [r["text"] for r in PB]
        for P in PA:
            assert [r["text"] for r in P] == texts, f"{st}: örnek sırası koşumlar arasında farklı"
        gold = np.array([r["gold"] for r in PB])
        N = len(gold)
        for P in PA:
            assert (np.array([r["gold"] for r in P]) == gold).all()
        predA = np.array([[r["pred"] for r in P] for P in PA])          # S×N
        probA = np.array([[r["skorlar"] for r in P] for P in PA])       # S×N×K
        predB = np.array([r["pred"] for r in PB])
        probB = np.array([r["skorlar"] for r in PB])                    # N×K
        S = predA.shape[0]
        okA = predA == gold[None, :]
        okB = predB == gold
        print(f"\n================ {st.upper()}  N={N}  K={K}  seeds={S}")
        accA = okA.mean(1)
        print(f"acc SetFit seed'ler: {np.round(accA, 4).tolist()} ort={accA.mean():.4f}±{accA.std(ddof=1):.4f} | LLM={okB.mean():.4f}")
        yaz(st, "genel", "tum", "accuracy", *ms(accA), okB.mean(), N)

        # ---------- 1. sınıf bazında recall + tahmin oranı + karışıklık
        gdag = np.bincount(gold, minlength=K) / N
        print("sınıf | n | gerçek oran | SetFit recall ort±std | LLM recall | SetFit tahmin oranı ort | LLM tahmin oranı | SetFit precision | LLM precision")
        for c in range(K):
            m = gold == c
            rA = okA[:, m].mean(1)
            tA = (predA == c).mean(1)
            precA = [okA[s, predA[s] == c].mean() if (predA[s] == c).any() else np.nan for s in range(S)]
            precB = okB[predB == c].mean() if (predB == c).any() else np.nan
            print(f"  {ad[c]:<36} {m.sum():>4} {gdag[c]:.3f} | {rA.mean():.3f}±{rA.std(ddof=1):.3f} | {okB[m].mean():.3f} | "
                  f"{tA.mean():.3f} | {(predB == c).mean():.3f} | {np.nanmean(precA):.3f} | {precB:.3f}")
            yaz(st, "sinif", ad[c], "recall", *ms(rA), okB[m].mean(), int(m.sum()))
            yaz(st, "sinif", ad[c], "precision", *ms(precA), precB, int(m.sum()))
            yaz(st, "sinif", ad[c], "tahmin_orani", *ms(tA), (predB == c).mean(), N, f"gercek_oran={gdag[c]:.3f}")
        # karışıklık matrisleri
        cmB = np.zeros((K, K), int)
        for g, p in zip(gold, predB):
            cmB[g, p] += 1
        cmA = np.zeros((K, K))
        for s in range(S):
            for g, p in zip(gold, predA[s]):
                cmA[g, p] += 1
        cmA /= S
        print("LLM karışıklık (satır=gerçek, sütun=tahmin):")
        for c in range(K):
            print(f"  {ad[c][:14]:<14} {cmB[c].tolist()}")
        print("SetFit karışıklık (5 seed ort.):")
        for c in range(K):
            print(f"  {ad[c][:14]:<14} {np.round(cmA[c], 1).tolist()}")
        # en çok karışan çiftler (yönlü gerçek→tahmin)
        for isim, cm in (("LLM", cmB), ("SetFit", cmA)):
            ciftler = sorted(((cm[i, j], i, j) for i in range(K) for j in range(K) if i != j), reverse=True)[:3]
            hata = N - np.trace(cm)
            txt = "; ".join(f"{ad[i]}→{ad[j]}: {v:.1f} ({v / hata:.0%} of errors)" for v, i, j in ciftler)
            print(f"  {isim} en çok karışan: {txt}")
            for v, i, j in ciftler:
                yaz(st, "karisiklik_" + isim.lower(), f"{ad[i]}->{ad[j]}", "adet",
                    v if isim == "SetFit" else None, None, v if isim == "LLM" else None, N,
                    f"hatalarin {v / hata:.3f}'i; diger taraf={cmB[i, j] if isim == 'SetFit' else cmA[i, j]:.1f}")

        # ---------- 2. LLM etiket yanlılığı + skor-önsel düzeltmesi (TANI)
        tB = np.bincount(predB, minlength=K) / N
        tv = 0.5 * np.abs(tB - gdag).sum()
        tvA = [0.5 * np.abs(np.bincount(predA[s], minlength=K) / N - gdag).sum() for s in range(S)]
        print(f"Tahmin dağılımı toplam-varyasyon mesafesi (gerçeğe): LLM={tv:.3f}  SetFit={np.mean(tvA):.3f}±{np.std(tvA, ddof=1):.3f}")
        yaz(st, "yanlilik", "tum", "TV_tahmin_vs_gercek", *ms(tvA), tv, N)
        mp = probB.mean(0)
        print(f"LLM ortalama skor (önsel) vektörü: {dict(zip(ad, np.round(mp, 3)))}")
        for c in range(K):
            yaz(st, "yanlilik", ad[c], "llm_ortalama_skor", None, None, mp[c], N)
        # (a) val-içi ortalama-skor bölmesi (contextual calibration benzeri; W=diag(1/mean p)) — in-sample, iyimser
        pc = probB / np.clip(mp, 1e-12, None)
        accC = (pc.argmax(1) == gold).mean()
        # (b) 2-kat çapraz: önseli yarıda kestir, diğer yarıda uygula; 20 rastgele bölme
        rng = np.random.default_rng(1234)
        cv = []
        for _ in range(20):
            perm = rng.permutation(N)
            h1, h2 = perm[: N // 2], perm[N // 2:]
            dog = 0
            for fit, ev in ((h1, h2), (h2, h1)):
                m_ = probB[fit].mean(0)
                dog += ((probB[ev] / np.clip(m_, 1e-12, None)).argmax(1) == gold[ev]).sum()
            cv.append(dog / N)
        # (c) log-uzayında ortalama çıkarma (log p - mean log p)
        lp = np.log(np.clip(probB, 1e-9, None))
        accL = ((lp - lp.mean(0)).argmax(1) == gold).mean()
        cvL = []
        rng = np.random.default_rng(1234)
        for _ in range(20):
            perm = rng.permutation(N)
            h1, h2 = perm[: N // 2], perm[N // 2:]
            dog = 0
            for fit, ev in ((h1, h2), (h2, h1)):
                dog += ((lp[ev] - lp[fit].mean(0)).argmax(1) == gold[ev]).sum()
            cvL.append(dog / N)
        sifir = (probB == 0).mean()
        tL = np.bincount((lp - lp.mean(0)).argmax(1), minlength=K) / N
        print(f"   log-ort çıkarma 2-kat CV={np.mean(cvL):.4f}±{np.std(cvL, ddof=1):.4f} (Δ={np.mean(cvL) - okB.mean():+.4f}); "
              f"skorların {sifir:.3f}'i 6 haneye yuvarlanınca tam 0 (log'da 1e-9'a kırpıldı → log varyantı yuvarlamaya duyarlı); "
              f"log-düzeltme sonrası tahmin oranları={dict(zip(ad, np.round(tL, 3)))}")
        yaz(st, "kalibrasyon_tani", "log_ort_cikarma_2kat_cv", "accuracy", None, None, float(np.mean(cvL)), N,
            f"std={np.std(cvL, ddof=1):.4f}; skor_sifir_orani={sifir:.3f} (yuvarlama artefakti riski)")
        duy = {}
        for eps in (1e-6, 1e-7, 1e-9, 1e-12):
            lpe = np.log(np.clip(probB, eps, None))
            duy[eps] = ((lpe - lpe.mean(0)).argmax(1) == gold).mean()
        print(f"   log-ort çıkarma kırpma duyarlılığı (eps→acc, val-içi): {{{', '.join(f'{k:.0e}: {v:.4f}' for k, v in duy.items())}}}")
        yaz(st, "kalibrasyon_tani", "log_ort_cikarma_kirpma_duyarliligi", "accuracy", None, None, None, N,
            "; ".join(f"eps={k:.0e}:{v:.4f}" for k, v in duy.items()))
        tCal = np.bincount(pc.argmax(1), minlength=K) / N
        print(f"Önsel düzeltme (TANI): ham={okB.mean():.4f} | ort-skor bölme (val-içi)={accC:.4f} (Δ={accC - okB.mean():+.4f}) | "
              f"2-kat CV={np.mean(cv):.4f}±{np.std(cv, ddof=1):.4f} (Δ={np.mean(cv) - okB.mean():+.4f}) | "
              f"log-ort çıkarma={accL:.4f} (Δ={accL - okB.mean():+.4f})")
        print(f"   düzeltme sonrası LLM tahmin oranları: {dict(zip(ad, np.round(tCal, 3)))}; çoğunluk={tCal.max():.3f}")
        yaz(st, "kalibrasyon_tani", "ort_skor_bolme_valici", "accuracy", None, None, accC, N, f"ham={okB.mean():.4f}; in-sample, iyimser")
        yaz(st, "kalibrasyon_tani", "ort_skor_bolme_2kat_cv", "accuracy", None, None, float(np.mean(cv)), N, f"std={np.std(cv, ddof=1):.4f}; 20 bolme")
        yaz(st, "kalibrasyon_tani", "log_ort_cikarma_valici", "accuracy", None, None, accL, N, "in-sample")
        yaz(st, "kalibrasyon_tani", "ort_skor_bolme_valici", "cogunluk_tahmin_orani", None, None, tCal.max(), N)
        for c in range(K):
            m = gold == c
            yaz(st, "kalibrasyon_tani", ad[c], "recall_duzeltme_sonrasi", None, None, (pc.argmax(1)[m] == c).mean(), int(m.sum()))

        # ---------- kalibrasyon (ECE, güven)
        confA = probA.max(2)
        eA = [ece(confA[s], okA[s]) for s in range(S)]
        confB = probB.max(1)
        eB = ece(confB, okB)
        print(f"ECE (10 kova, max-olasılık): SetFit={np.mean(eA):.3f}±{np.std(eA, ddof=1):.3f}  LLM={eB:.3f} | ort güven SetFit={confA.mean():.3f} LLM={confB.mean():.3f}")
        yaz(st, "kalibrasyon", "tum", "ECE", *ms(eA), eB, N)
        yaz(st, "kalibrasyon", "tum", "ortalama_guven", *ms(confA.mean(1)), confB.mean(), N)

        # ---------- 3. seed varyansı ve örneklem içeriği
        fs_ort_uz, fs_sim, fs_uz_sinif = [], [], []
        val = jl(WS / "data" / st / "val.jsonl")
        assert [r["text"] for r in val] == texts, "val sırası preds ile aynı değil"
        val_uz = np.array([nkel(t) for t in texts])
        # TF-IDF (val+fewshot sözlüğü) → her seed için few-shot sınıf merkezinin, val sınıf merkezine kosinüsü
        from sklearn.feature_extraction.text import TfidfVectorizer
        fs_all = {s: jl(WS / "data" / st / f"fewshot_8_seed{s}.jsonl") for s, _, _ in A}
        vec = TfidfVectorizer(lowercase=True, sublinear_tf=True, min_df=1)
        vec.fit(texts + [r["text"] for s in fs_all for r in fs_all[s]])
        Xv = vec.transform(texts)
        vc = np.vstack([np.asarray(Xv[gold == c].mean(0)).ravel() for c in range(K)])
        vc /= np.linalg.norm(vc, axis=1, keepdims=True) + 1e-12
        for s, _, _ in A:
            fs = fs_all[s]
            uz = [nkel(r["text"]) for r in fs]
            fs_ort_uz.append(np.mean(uz))
            Xf = vec.transform([r["text"] for r in fs]).toarray()
            lab = np.array([r["label"] for r in fs])
            sims, sinif_uz = [], []
            for c in range(K):
                fc = Xf[lab == c].mean(0)
                fc /= np.linalg.norm(fc) + 1e-12
                sims.append(float(fc @ vc[c]))
                sinif_uz.append(float(np.mean(np.array(uz)[lab == c])))
            fs_sim.append(np.mean(sims))
            fs_uz_sinif.append(sinif_uz)
        r_uz = np.corrcoef(fs_ort_uz, accA)[0, 1]
        r_sim = np.corrcoef(fs_sim, accA)[0, 1]
        print(f"Seed varyansı: acc std={accA.std(ddof=1):.4f}, aralık={accA.max() - accA.min():.4f}")
        print(f"  few-shot ort. uzunluk (kelime) seed başına: {np.round(fs_ort_uz, 1).tolist()} (val ort={val_uz.mean():.1f}) → r(uzunluk, acc)={r_uz:+.2f} (n={S})")
        print(f"  few-shot sınıf-merkezi ↔ val sınıf-merkezi TF-IDF kosinüs ort: {np.round(fs_sim, 3).tolist()} → r(benzerlik, acc)={r_sim:+.2f} (n={S})")
        print(f"  few-shot sınıf başına ort uzunluk: {np.round(fs_uz_sinif, 1).tolist()}")
        for i, (s, _, _) in enumerate(A):
            tA_ = np.bincount(predA[i], minlength=K) / N
            rec = [okA[i, gold == c].mean() for c in range(K)]
            print(f"  seed{s}: acc={accA[i]:.4f} recall={np.round(rec, 3).tolist()} tahmin oranı={np.round(tA_, 3).tolist()} fs_uz={fs_ort_uz[i]:.1f} fs_sim={fs_sim[i]:.3f}")
            yaz(st, "seed", f"seed{s}", "accuracy", accA[i], None, None, N,
                f"fs_ort_uzunluk={fs_ort_uz[i]:.1f}; fs_tfidf_sim={fs_sim[i]:.3f}; cogunluk_tahmin={tA_.max():.3f}; recall={'/'.join(f'{x:.3f}' for x in rec)}")
        yaz(st, "seed", "korelasyon", "r(fs_uzunluk,acc)", r_uz, None, None, S, "n=5, yalniz betimsel")
        yaz(st, "seed", "korelasyon", "r(fs_tfidf_sim,acc)", r_sim, None, None, S, "n=5, yalniz betimsel")
        # sınıf recall std'si: varyansı hangi sınıf taşıyor
        rstd = [okA[:, gold == c].mean(1).std(ddof=1) for c in range(K)]
        print(f"  sınıf recall std (seed'ler arası): {dict(zip(ad, np.round(rstd, 3)))}")
        # seed'ler arası örnek-düzeyi kararlılık
        nok = okA.sum(0)
        dag = Counter(nok.tolist())
        kararsiz = ((nok > 0) & (nok < S)).mean()
        print(f"  örnek başına doğru seed sayısı dağılımı: {dict(sorted(dag.items()))} → kararsız örnek oranı={kararsiz:.3f}")
        yaz(st, "seed", "ornek_kararliligi", "kararsiz_oran(0<dogru_seed<S)", kararsiz, None, None, N)
        yaz(st, "seed", "ornek_kararliligi", "hep_yanlis_oran(dogru_seed=0)", (nok == 0).mean(), None, None, N)

        # ---------- 4. tamamlayıcılık
        cogA = nok >= (S // 2 + 1)                     # çoğunluk seed'inde doğru
        oyA = np.array([np.bincount(predA[:, i], minlength=K).argmax() for i in range(N)])
        acc_oy = (oyA == gold).mean()
        b_dogru_a_yanlis = (okB & ~cogA).mean()
        a_dogru_b_yanlis = (~okB & cogA).mean()
        oracle_cog = (okB | cogA).mean()
        oracle_seed = [(okB | okA[s]).mean() for s in range(S)]
        ikisi_yanlis = (~okB & ~cogA).mean()
        print(f"Tamamlayıcılık: LLM✓ SetFit(çoğ.)✗={b_dogru_a_yanlis:.3f} | SetFit✓ LLM✗={a_dogru_b_yanlis:.3f} | ikisi ✗={ikisi_yanlis:.3f} | "
              f"oracle(çoğ.)={oracle_cog:.4f} | oracle seed-başı={np.mean(oracle_seed):.4f}±{np.std(oracle_seed, ddof=1):.4f} | 5-seed oy acc={acc_oy:.4f}")
        yaz(st, "tamamlayicilik", "llm_dogru_setfit_cog_yanlis", "oran", None, None, b_dogru_a_yanlis, N)
        yaz(st, "tamamlayicilik", "setfit_cog_dogru_llm_yanlis", "oran", None, None, a_dogru_b_yanlis, N)
        yaz(st, "tamamlayicilik", "ikisi_yanlis", "oran", None, None, ikisi_yanlis, N)
        yaz(st, "tamamlayicilik", "oracle_seed_basi", "accuracy", *ms(oracle_seed), None, N, "max(SetFit_s, LLM) ust sinir")
        yaz(st, "tamamlayicilik", "oracle_cogunluk", "accuracy", None, None, oracle_cog, N)
        yaz(st, "tamamlayicilik", "setfit_5seed_oy", "accuracy", acc_oy, None, None, N, "ensemble (A9) referansi")
        # SetFit güveni düşükken LLM doğruluğu (seed başına çeyrekler; seed ortalaması)
        print("SetFit güven çeyreği (seed içi) | SetFit acc | LLM acc (aynı örnekler) | LLM daha iyi?")
        for q in range(4):
            aq, bq = [], []
            for s in range(S):
                kes = np.quantile(confA[s], [0, .25, .5, .75, 1.0])
                m = (confA[s] >= kes[q]) & ((confA[s] < kes[q + 1]) if q < 3 else (confA[s] <= kes[q + 1]))
                aq.append(okA[s, m].mean()); bq.append(okB[m].mean())
            print(f"  Q{q + 1} | {np.mean(aq):.3f}±{np.std(aq, ddof=1):.3f} | {np.mean(bq):.3f}±{np.std(bq, ddof=1):.3f} | {np.mean(bq) - np.mean(aq):+.3f}")
            yaz(st, "setfit_guven_ceyregi", f"Q{q + 1}", "accuracy", *ms(aq), float(np.mean(bq)), None, f"llm_std={np.std(bq, ddof=1):.3f}")
        # basit yönlendirme simülasyonu: sabit oranlar (val'de seçim YOK) — en düşük güvenli %k → LLM
        for k in (0.10, 0.20, 0.30):
            rt = []
            for s in range(S):
                kes = np.quantile(confA[s], k)
                m = confA[s] <= kes
                rt.append(np.where(m, okB, okA[s]).mean())
            print(f"  router(en düşük SetFit güvenli %{int(k * 100)} → LLM): acc={np.mean(rt):.4f}±{np.std(rt, ddof=1):.4f} (Δ vs SetFit={np.mean(rt) - accA.mean():+.4f}); LLM çağrı oranı={k:.2f}")
            yaz(st, "router_sim", f"dusuk_guven_%{int(k * 100)}_llm", "accuracy", *ms(rt), None, N,
                f"delta_vs_setfit={np.mean(rt) - accA.mean():+.4f}; sabit oran, val'de secim yok")
        # güven-ağırlıklı olasılık birleşimi (eşit ağırlık, ayar yok)
        mix = [((probA[s] + probB) / 2).argmax(1) == gold for s in range(S)]
        mixacc = [m.mean() for m in mix]
        print(f"  olasılık ortalaması (SetFit_s + LLM)/2: acc={np.mean(mixacc):.4f}±{np.std(mixacc, ddof=1):.4f} (Δ={np.mean(mixacc) - accA.mean():+.4f})")
        yaz(st, "router_sim", "olasilik_ort_esit", "accuracy", *ms(mixacc), None, N, f"delta_vs_setfit={np.mean(mixacc) - accA.mean():+.4f}; ayarsiz")
        # LLM marjı vs doğruluk
        srt = np.sort(probB, 1)
        marj = srt[:, -1] - srt[:, -2]
        kes = np.quantile(marj, [0, .25, .5, .75, 1.0])
        print("LLM marj çeyreği (top1−top2) | marj aralığı | LLM acc | SetFit acc (ort)")
        for q in range(4):
            m = (marj >= kes[q]) & ((marj < kes[q + 1]) if q < 3 else (marj <= kes[q + 1]))
            print(f"  Q{q + 1} | [{kes[q]:.3f},{kes[q + 1]:.3f}] | {okB[m].mean():.3f} | {okA[:, m].mean():.3f}  n={m.sum()}")
            yaz(st, "llm_marj_ceyregi", f"Q{q + 1}", "accuracy", okA[:, m].mean(), okA[:, m].mean(1).std(ddof=1), okB[m].mean(), int(m.sum()),
                f"marj=[{kes[q]:.3f},{kes[q + 1]:.3f}]")
        # yüksek güvenli LLM tahmini (pseudo-label hammaddesi): marjın en üst %25 / %10'u
        for k in (0.25, 0.10):
            m = marj >= np.quantile(marj, 1 - k)
            print(f"  LLM en güvenli %{int(k * 100)}: acc={okB[m].mean():.3f}; sınıf dağılımı={dict(zip(ad, np.round(np.bincount(predB[m], minlength=K) / m.sum(), 2)))}")
            yaz(st, "llm_en_guvenli", f"ust_%{int(k * 100)}", "accuracy", None, None, okB[m].mean(), int(m.sum()),
                "pseudo-label hammaddesi; sinif dagilimi=" + "/".join(f"{x:.2f}" for x in np.bincount(predB[m], minlength=K) / m.sum()))

        # sınıf-dengeli seçim: her sınıf için o sınıfın LLM olasılığı en yüksek k örnek (ham ve log-ort düzeltmeli skorla)
        lpc = lp - lp.mean(0)
        for isim, M in (("ham", probB), ("log_ort_duzeltmeli", lpc)):
            for k in (8, 16, 32):
                dogru, top, sinif_acc = 0, 0, []
                for c in range(K):
                    idx = np.argsort(-M[:, c])[:k]
                    d_ = (gold[idx] == c).sum()
                    dogru += d_; top += len(idx); sinif_acc.append(d_ / len(idx))
                print(f"  sınıf-dengeli LLM sahte-etiket ({isim}, sınıf başına en emin {k}): acc={dogru / top:.3f}; sınıf başına={np.round(sinif_acc, 2).tolist()}")
                yaz(st, "llm_dengeli_secim", f"{isim}_k{k}", "accuracy", None, None, dogru / top, top,
                    "sinif basina=" + "/".join(f"{x:.2f}" for x in sinif_acc) + "; val uzerinde, transdüktif tani")

        # ---------- 5. uzunluk çeyrekleri
        kes = np.quantile(val_uz, [0, .25, .5, .75, 1.0])
        print("Uzunluk çeyreği (kelime) | aralık | n | SetFit acc ort±std | LLM acc")
        for q in range(4):
            m = (val_uz >= kes[q]) & ((val_uz < kes[q + 1]) if q < 3 else (val_uz <= kes[q + 1]))
            aq = okA[:, m].mean(1)
            print(f"  Q{q + 1} | [{kes[q]:.0f},{kes[q + 1]:.0f}] | {m.sum()} | {aq.mean():.3f}±{aq.std(ddof=1):.3f} | {okB[m].mean():.3f}")
            yaz(st, "uzunluk_ceyregi", f"Q{q + 1}[{kes[q]:.0f},{kes[q + 1]:.0f}]", "accuracy", *ms(aq), okB[m].mean(), int(m.sum()))

        # ---------- 6. maliyet
        egA = [mtr.get(f"egitim_sure_sn_{st}") for _, _, mtr in A]
        msA = [mtr.get(f"ornek_basina_ms_{st}") for _, _, mtr in A]
        msB = Bm.get(f"ornek_basina_ms_{st}")
        eg_m, eg_s = ms(egA)
        ms_m, ms_s = ms(msA)
        be = eg_m * 1000 / (msB - ms_m) if msB and msB > ms_m else float("nan")
        print(f"Maliyet: SetFit eğitim={eg_m:.1f}±{eg_s:.1f} s ({8 * K} etiket, {A[0][2].get(f'n_egitim_cift_{st}')} çift) | "
              f"SetFit çıkarım={ms_m:.1f}±{ms_s:.1f} ms/örnek | LLM={msB:.1f} ms/örnek | "
              f"başabaş (SetFit eğitim+çıkarım = LLM çıkarım) ≈ {be:.0f} örnek | LLM/SetFit hız oranı={msB / ms_m:.1f}×")
        yaz(st, "maliyet", "setfit", "egitim_sure_sn", eg_m, eg_s, 0.0, None, f"etiket={8 * K}")
        yaz(st, "maliyet", "tum", "ms_per_ornek", ms_m, ms_s, msB, None)
        yaz(st, "maliyet", "tum", "basabas_ornek_sayisi(duvar_saati)", be, None, None, None, "SetFit egitim / (LLM ms - SetFit ms)")
        if st in ("trec", "agnews", "sst2", "cr") and f"val_etiket_kutlesi_{st}" in Bm:
            yaz(st, "llm_yonerge", "tum", "etiket_kutlesi", None, None, Bm[f"val_etiket_kutlesi_{st}"], N, "etiket jetonlarina dusen olasilik kutlesi")

        # ---------- 7. küçük sınıf uyarısı
        for c in range(K):
            n_c = int((gold == c).sum())
            if n_c < 30:
                se = math.sqrt(0.5 * 0.5 / n_c)
                print(f"UYARI küçük sınıf: {ad[c]} n={n_c} → 1 örnek = {100 / n_c:.1f} puan recall; SE(p=.5)≈{se:.3f}")
                yaz(st, "kucuk_sinif", ad[c], "n", None, None, None, n_c, f"1 ornek={100 / n_c:.1f} puan recall; SE~{se:.3f}")

    # toplam maliyet
    egT = [mtr.get("egitim_sure_sn") for _, _, mtr in A]
    ciT = [mtr.get("cikarim_sure_sn") for _, _, mtr in A]
    print(f"\nTOPLAM: SetFit eğitim {np.mean(egT):.0f}±{np.std(egT, ddof=1):.0f} s, çıkarım {np.mean(ciT):.0f}±{np.std(ciT, ddof=1):.0f} s | "
          f"LLM çıkarım {Bm['cikarim_sure_sn']:.0f} s, yükleme {Bm.get('model_yukleme_sn')} s | param SetFit {A[0][2].get('param_sayisi')} LLM {Bm.get('param_sayisi')}")
    yaz("tum", "maliyet", "toplam", "egitim_sure_sn", *ms(egT), 0.0, None)
    yaz("tum", "maliyet", "toplam", "cikarim_sure_sn", *ms(ciT), Bm["cikarim_sure_sn"], None)

    p = Path(a.csv)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(SATIRLAR[0].keys()))
        w.writeheader()
        w.writerows(SATIRLAR)
    print(f"\n→ {p} ({len(SATIRLAR)} satır)")


if __name__ == "__main__":
    main()
