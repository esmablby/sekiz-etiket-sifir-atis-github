# -*- coding: utf-8 -*-
"""tahlil_tur1.py — K4c tur 1 tahlili (deney-tahlilci). Yalnız OKUR; hiçbir koşum/kart dosyasına yazmaz.
Çıktı: sonuclar/tahlil-tur1-veri.json (+ stdout özet). Test dosyaları AÇILMAZ (U∩test manifestten).

Bölümler:
  1) aşama-3 koşumlarını topla; seed-eşli Δ (vs baseline_setfit, vs baseline_llm0 sabit), p (eşleştirilmiş t, Wilcoxon)
  2) H01 kill + İNCELE eşikleri + eşiğe-yakın protokolü 5 denetim (a)-(e) — önbellek üzerinde bağımsız yeniden hesap
  3) H01 (e) başarısızsa ek teşhis: önsel vektörü karşılaştırması, permütasyon kontrolü, ölçek duyarlılığı, sınıf recall
  4) H02 kill (erken kol dahil), std karşılaştırması (keşifsel/ön-kayıtlı ayrımı rapor metninde)
  5) H03 kill + İNCELE(2) teşhisi: P_k saflığı, öğrenci tahmin dağılımı, H01 ile karşılaştırma, P_k~val yakın-kopya
  6) TREC karışıklık matrisleri
Kullanım: $env:PYTHONUTF8="1"; & $PY scripts/tahlil_tur1.py
"""
import itertools
import json
import re
import sys
from pathlib import Path

import numpy as np
from scipy import stats

WS = Path(__file__).resolve().parents[1]
RUNS = WS / "runs"
DATA = WS / "data"
OB = WS / "onbellek" / "llm0"
SETLER = ["sst2", "cr", "trec", "agnews"]
LLM0 = 0.69883
LLM0_RUN = "20261018-052349_baseline_llm0_s0"
out = {}


def jl(p):
    with open(p, encoding="utf-8") as f:
        return [json.loads(x) for x in f if x.strip()]


def norm(t):
    return t.lower().strip()


# ---------------------------------------------------------------- 1) koşumlar
runs = {}
for d in sorted(RUNS.iterdir()):
    if not d.is_dir() or not (d / "config.json").exists() or not (d / "metrics.json").exists():
        continue
    c = json.loads((d / "config.json").read_text(encoding="utf-8"))
    if c.get("asama") != 3:
        continue
    v = c["varyant"]
    s = int(c["seed"])
    runs.setdefault(v, {})[s] = (d, json.loads((d / "metrics.json").read_text(encoding="utf-8")))
print("aşama-3 varyantlar:", {v: sorted(x) for v, x in runs.items()})
metrikler = [f"val_acc_{s}" for s in SETLER] + ["val_acc_ort"]


def vec(v, m):
    return np.array([runs[v][k][1][m] for k in range(5)])


def paired(a, b):
    d = a - b
    t = stats.ttest_rel(a, b)
    try:
        w = stats.wilcoxon(a, b).pvalue
    except ValueError:
        w = float("nan")
    return dict(d=d.tolist(), ort=float(d.mean()), std=float(d.std(ddof=1)), p_t=float(t.pvalue), p_w=float(w),
                n_pos=int((d > 0).sum()), n_neg=int((d < 0).sum()))


llm0_m = json.loads((RUNS / LLM0_RUN / "metrics.json").read_text(encoding="utf-8"))
tab = {}
for v in ["H01_llm_kalib_u400", "H02_hibrit_pl8", "H03_sifir_etiket_pl8", "baseline_setfit"]:
    tab[v] = {}
    for m in metrikler:
        a = vec(v, m)
        r = dict(ort=float(a.mean()), std=float(a.std(ddof=1)), vals=a.tolist())
        if v != "baseline_setfit":
            r["vs_sf"] = paired(a, vec("baseline_setfit", m))
        base = llm0_m[m]
        r["vs_llm0"] = dict(d=(a - base).tolist(), ort=float((a - base).mean()),
                            p_t1=float(stats.ttest_1samp(a - base, 0).pvalue), base=base)
        tab[v][m] = r
out["tablo"] = tab
for v, r in tab.items():
    print(f"\n== {v}")
    for m, x in r.items():
        s = f"  {m:14s} {x['ort']:.4f}±{x['std']:.4f}  vsLLM0 {100*x['vs_llm0']['ort']:+.2f}"
        if "vs_sf" in x:
            s += f"  vsSF {100*x['vs_sf']['ort']:+.2f} (p_t={x['vs_sf']['p_t']:.3f}, +{x['vs_sf']['n_pos']}/-{x['vs_sf']['n_neg']}) dk={[round(100*q,1) for q in x['vs_sf']['d']]}"
        print(s)

# ---------------------------------------------------------------- 2) H01
h01 = {}
o = vec("H01_llm_kalib_u400", "val_acc_ort")
h01["kill_i"] = dict(ort_delta=float(o.mean() - LLM0), tetik=bool(o.mean() - LLM0 <= 0.010))
h01["kill_ii"] = dict(n_le0=int(((o - LLM0) <= 0).sum()), tetik=bool(((o - LLM0) <= 0).sum() >= 2))
set_d = {s: (vec("H01_llm_kalib_u400", f"val_acc_{s}") - llm0_m[f"val_acc_{s}"]) for s in SETLER}
h01["set_delta_seed"] = {s: (100 * d).round(2).tolist() for s, d in set_d.items()}
TAVAN = dict(sst2=0.950, cr=0.924, trec=0.974, agnews=0.938)
h01["incele_1_set_gt30"] = {s: bool((d > 0.30).any()) for s, d in set_d.items()}
h01["incele_2_ort_gt15"] = bool(o.mean() - LLM0 > 0.15)
h01["incele_3_gt0894"] = bool(o.mean() > 0.894)
h01["kirmizi"] = {s: bool((vec("H01_llm_kalib_u400", f"val_acc_{s}") > TAVAN[s]).any()) for s in SETLER}
h01["ag_bandda_25_30"] = [bool(0.25 <= x <= 0.30) for x in set_d["agnews"]]

# (a) statik + çalışma-anı
src = (WS / "varyantlar" / "H01_llm_kalib" / "kalibre.py").read_text(encoding="utf-8")
gold_satir = [ln.strip() for ln in src.splitlines() if "_gold" in ln]
label_satir = [ln.strip() for ln in src.splitlines() if re.search(r"\[\s*[\"']label[\"']\s*\]", ln)]
for yard in ["ortak_onbellek.py"]:
    s2 = (WS / "varyantlar" / "llm_onbellek" / yard).read_text(encoding="utf-8")
    gold_satir += [f"{yard}: " + ln.strip() for ln in s2.splitlines() if "_gold" in ln]
erisim = {}
for k in range(5):
    d = runs["H01_llm_kalib_u400"][k][0]
    acilan = json.loads((d / "dosya_erisim.json").read_text(encoding="utf-8"))["acilan_data_dosyalari"]
    erisim[k] = dict(n=len(acilan), gold=[a for a in acilan if "_gold" in Path(a).name],
                     test=[a for a in acilan if Path(a).name == "test.jsonl"],
                     metrics_gold=runs["H01_llm_kalib_u400"][k][1]["denetim_gold_dosya_erisim"])
h01["a"] = dict(statik_gold_satirlari=gold_satir, statik_label_okuma=label_satir, calisma_ani=erisim,
                gecti=all(not e["gold"] and not e["test"] and e["metrics_gold"] == 0 for e in erisim.values()))

# (b) U∩val yeniden; U∩test manifestten (test açılmaz); U∩fewshot bilgi
dm = json.loads((DATA / "data_manifest.json").read_text(encoding="utf-8"))
b_ = {}
for s in SETLER:
    U = [norm(r["text"]) for r in jl(DATA / s / "unlabeled_2000.jsonl")]
    V = {norm(r["text"]) for r in jl(DATA / s / "val.jsonl")}
    F = set()
    for k in range(5):
        F |= {norm(r["text"]) for r in jl(DATA / s / f"fewshot_8_seed{k}.jsonl")}
    b_[s] = dict(u_val=sum(u in V for u in U), u_fewshot=sum(u in F for u in U),
                 u_test_manifest=dm["setler"][s]["sizinti"]["son_durum"]["unlabeled∩test"], n_u_tekil=len(set(U)))
h01["b"] = dict(setler=b_, gecti=all(x["u_val"] == 0 and x["u_test_manifest"] == 0 for x in b_.values()))


def softmax(S):
    Z = np.exp(S - S.max(1, keepdims=True))
    return Z / Z.sum(1, keepdims=True)


# (c) önbellek val argmax vs ebeveyn preds — bağımsız
c_ = {}
cache = {}
for s in SETLER:
    Sv = np.load(OB / f"logp_{s}_val.npy"); iv = np.load(OB / f"idx_{s}_val.npy").astype(int)
    Su = np.load(OB / f"logp_{s}_u2000.npy"); iu = np.load(OB / f"idx_{s}_u2000.npy").astype(int)
    Scf = np.load(OB / f"logp_{s}_icerikserbest.npy")
    vrows = jl(DATA / s / "val.jsonl")
    gold = np.array([int(vrows[i]["label"]) for i in iv])
    par = jl(RUNS / LLM0_RUN / f"preds_{s}.jsonl")
    assert len(par) == len(iv)
    metin_ok = all(par[j]["text"] == vrows[iv[j]]["text"] for j in range(len(iv)))
    pp = np.array([p["pred"] for p in par]); ps = np.array([p["skorlar"] for p in par])
    uyum = float((Sv.argmax(1) == pp).mean())
    maxdp = float(np.abs(softmax(Sv) - ps).max())
    c_[s] = dict(metin_sira_ayni=metin_ok, argmax_uyum=uyum, max_abs_dp=maxdp,
                 not_="ebeveyn skorları 6 haneye yuvarlı → |Δp| ≤ 5e-7 yuvarlama tabanı")
    cache[s] = dict(Sv=Sv, iv=iv, Su=Su, iu=iu, Scf=Scf, gold=gold)
h01["c"] = dict(setler=c_, gecti=all(x["argmax_uyum"] == 1.0 and x["max_abs_dp"] < 1e-5 and x["metin_sira_ayni"]
                                      for x in c_.values()))

perm = np.random.RandomState(1234).permutation(2000)


def uk(s, k):
    upos = {u: j for j, u in enumerate(cache[s]["iu"])}
    return [upos[u] for u in perm[k * 400:(k + 1) * 400]]


def acc(pred, gold):
    return float((np.asarray(pred) == gold).mean())


def recall(pred, gold, K):
    return [float((pred[gold == c] == c).mean()) for c in range(K)]


# yeniden hesap + (d) içerik-serbest
yeniden, d_ = {}, {}
for s in SETLER:
    C = cache[s]; S = C["Sv"]; g = C["gold"]
    ham = acc(S.argmax(1), g)
    accs = [acc((S - C["Su"][uk(s, k)].mean(0)).argmax(1), g) for k in range(5)]
    met = vec("H01_llm_kalib_u400", f"val_acc_{s}").tolist()
    yeniden[s] = dict(ham=ham, k=accs, metrics=met, ayni=bool(np.allclose(accs, met)))
    cf = acc((S - C["Scf"].mean(0)).argmax(1), g)
    cf_tek = {nm: acc((S - C["Scf"][i]).argmax(1), g) for i, nm in enumerate(["N/A", "''", "[MASK]"])}
    d_[s] = dict(cf_acc=cf, cf_delta=cf - ham, cf_tek=cf_tek, u400_delta_ort=float(np.mean(accs) - ham),
                 ayni_yon=bool(np.sign(cf - ham) == np.sign(np.mean(accs) - ham)))
h01["yeniden_hesap"] = yeniden
h01["d"] = dict(setler=d_, ag_gecti=bool(d_["agnews"]["cf_delta"] > 0))

# (e) negatif kontrol
C = cache["agnews"]; S = C["Sv"]; g = C["gold"]
Sn = np.load(OB / "logp_agnews_negkontrol_sst2.npy")
ham = acc(S.argmax(1), g)
neg_acc = acc((S - Sn.mean(0)).argmax(1), g)
h01["e"] = dict(neg_acc=neg_acc, neg_delta=neg_acc - ham, esik=0.20, gecti=bool(neg_acc - ham < 0.20))

# ---------------------------------------------------------------- 3) (e) ek teşhis (yalnız tanı; seçim yok)
K = 4
bU = [C["Su"][uk("agnews", k)].mean(0) for k in range(5)]
bN = Sn.mean(0); bCF = C["Scf"].mean(0); bV = S.mean(0)  # bV: transdüktif (val'in kendi etiketsiz skorları) referans


def merk(b):
    return (b - b.mean()).round(3).tolist()


tesh = dict(onsel_merkezli=dict(U0=merk(bU[0]), U_ort=merk(np.mean(bU, 0)), negSST2=merk(bN), icerikserbest=merk(bCF),
                                val_transduktif=merk(bV)))
tesh["onsel_fark_Linf"] = dict(neg_vs_U=float(np.abs((bN - bN.mean()) - (bU[0] - bU[0].mean())).max()),
                               cf_vs_U=float(np.abs((bCF - bCF.mean()) - (bU[0] - bU[0].mean())).max()),
                               U_k_arasi=float(max(np.abs((b - b.mean()) - (bU[0] - bU[0].mean())).max() for b in bU)))
# U içinde ham argmax dağılımı vs SST-2 negkontrol argmax dağılımı
tesh["ham_argmax_dagilim"] = dict(val=np.bincount(S.argmax(1), minlength=K).tolist(),
                                  U2000=np.bincount(C["Su"].argmax(1), minlength=K).tolist(),
                                  negSST2=np.bincount(Sn.argmax(1), minlength=K).tolist(),
                                  val_gold=np.bincount(g, minlength=K).tolist())
# permütasyon kontrolü: b_U0'ın 23 sınıf-permütasyonu (doğru eşleme dışında) → kazanç olmamalı
pacc = []
for p in itertools.permutations(range(K)):
    if p == tuple(range(K)):
        continue
    pacc.append(acc((S - bU[0][list(p)]).argmax(1), g))
tesh["permutasyon"] = dict(n=len(pacc), max=max(pacc), medyan=float(np.median(pacc)), min=min(pacc), ham=ham,
                           dogru=acc((S - bU[0]).argmax(1), g))
# ölçek duyarlılığı: α·b_U0 ve α·b_neg
tesh["olcek"] = {f"{a:.2f}": dict(U0=acc((S - a * bU[0]).argmax(1), g), neg=acc((S - a * bN).argmax(1), g))
                 for a in [0, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 2.0]}
# yalnız World bileşeni: b = (bU0[World]-ort, 0,0,0)
bw = np.zeros(K); bw[0] = (bU[0] - bU[0].mean())[0]
tesh["yalniz_world_offset"] = acc((S - bw).argmax(1), g)
tesh["transduktif_val_onsel"] = acc((S - bV).argmax(1), g)
tesh["recall"] = dict(ham=recall(S.argmax(1), g, K), U0=recall((S - bU[0]).argmax(1), g, K),
                      neg=recall((S - bN).argmax(1), g, K), cf=recall((S - bCF).argmax(1), g, K))
tesh["uyum_U0_neg_tahmin"] = float(((S - bU[0]).argmax(1) == (S - bN).argmax(1)).mean())
h01["e_teshis"] = tesh
# ablasyonlar metrics'ten (A1 aritmetik, A3 U-boyu) ortalama
abl = {}
for key in ["abl_aritmetik_val_acc_ort", "abl_icerikserbest_val_acc_ort", "abl_u10_val_acc_ort", "abl_u50_val_acc_ort",
            "abl_u100_val_acc_ort", "abl_u400_val_acc_ort", "abl_u2000_val_acc_ort", "abl_aritmetik_val_acc_agnews",
            "abl_u10_val_acc_agnews"]:
    a = vec("H01_llm_kalib_u400", key)
    abl[key] = dict(ort=float(a.mean()), std=float(a.std(ddof=1)))
h01["ablasyon_ozet"] = abl
h01["ikincil"] = {s: dict(tv_ham=runs["H01_llm_kalib_u400"][0][1][f"val_tv_ham_{s}"],
                          tv=float(vec("H01_llm_kalib_u400", f"val_tv_{s}").mean()),
                          ece_ham=runs["H01_llm_kalib_u400"][0][1][f"val_ece_ham_{s}"],
                          ece=float(vec("H01_llm_kalib_u400", f"val_ece_{s}").mean()),
                          f1=float(vec("H01_llm_kalib_u400", f"val_f1macro_{s}").mean()))
                  for s in SETLER}
out["H01"] = h01
print("\n== H01", json.dumps({k: h01[k] for k in ["kill_i", "kill_ii", "set_delta_seed", "ag_bandda_25_30",
                                                    "incele_2_ort_gt15", "kirmizi"]}, ensure_ascii=False))
print("  (a)", h01["a"]["gecti"], h01["a"]["statik_gold_satirlari"], h01["a"]["statik_label_okuma"])
print("  (b)", h01["b"])
print("  (c)", h01["c"])
print("  yeniden", {s: (x["ayni"], round(x["ham"], 4)) for s, x in yeniden.items()})
print("  (d)", json.dumps(h01["d"], ensure_ascii=False))
print("  (e)", h01["e"])
print("  teşhis", json.dumps(tesh, ensure_ascii=False, indent=1))
print("  ablasyon", json.dumps(abl))
print("  ikincil", json.dumps(h01["ikincil"]))

# ---------------------------------------------------------------- 4) H02
h02 = {}
dk = vec("H02_hibrit_pl8", "val_acc_ort") - vec("baseline_setfit", "val_acc_ort")
h02["delta_k"] = (100 * dk).round(3).tolist()
h02["erken_kol_s0_s2_ucu_negatif"] = bool((dk[:3] < 0).all())
h02["kill_ii"] = dict(ort=float(100 * dk.mean()), tetik=bool(dk.mean() <= 0.005))
a_ = vec("H02_hibrit_pl8", "val_acc_ort"); b2 = vec("baseline_setfit", "val_acc_ort")
F = a_.var(ddof=1) / b2.var(ddof=1)
h02["std"] = dict(h02=float(a_.std(ddof=1)), sf=float(b2.std(ddof=1)), F=float(F),
                  p_F_tek_yon=float(stats.f.cdf(F, 4, 4)), p_levene=float(stats.levene(a_, b2).pvalue),
                  std_seed0_haric_sf=float(b2[1:].std(ddof=1)), std_seed0_haric_h02=float(a_[1:].std(ddof=1)))
sure = [runs["H02_hibrit_pl8"][k][1].get("egitim_sure_orani_ebeveyn") for k in range(5)]
h02["egitim_sure_orani"] = sure
h02["incele"] = dict(ort_gt5=bool(dk.mean() > 0.05),
                     set_gt6={s: bool(((vec("H02_hibrit_pl8", f"val_acc_{s}") - vec("baseline_setfit", f"val_acc_{s}")) > 0.06).any()) for s in SETLER},
                     ag_gt0900=bool((vec("H02_hibrit_pl8", "val_acc_agnews") > 0.900).any()))
# P_k sha aynı mı (H02 vs H03)
h02["pk_sha_ayni_H03"] = all(runs["H02_hibrit_pl8"][k][1][f"pseudo_sha256_{s}"] == runs["H03_sifir_etiket_pl8"][k][1][f"pseudo_sha256_{s}"]
                             for k in range(5) for s in SETLER)
out["H02"] = h02
print("\n== H02", json.dumps(h02, ensure_ascii=False))

# ---------------------------------------------------------------- 5) H03
h03 = {}
o3 = vec("H03_sifir_etiket_pl8", "val_acc_ort")
h03["kill_i_erken"] = bool((o3[:3] <= 0.709).all())
h03["kill_ii"] = dict(ort_delta=float(o3.mean() - LLM0), tetik=bool(o3.mean() - LLM0 <= 0.010))
h03["set_vs_ogretmen"] = {s: (100 * (vec("H03_sifir_etiket_pl8", f"val_acc_{s}") - llm0_m[f"val_acc_{s}"])).round(1).tolist() for s in SETLER}
h03["incele_1_vsSF_gt2"] = float(100 * (o3 - b2).mean())
h03["incele_2_set_gt28"] = {s: bool(((vec("H03_sifir_etiket_pl8", f"val_acc_{s}") - llm0_m[f"val_acc_{s}"]) > 0.28).any()) for s in SETLER}
h03["ag_vs_H01_seed"] = (100 * (vec("H03_sifir_etiket_pl8", "val_acc_agnews") - vec("H01_llm_kalib_u400", "val_acc_agnews"))).round(1).tolist()
h03["kirmizi"] = {s: bool((vec("H03_sifir_etiket_pl8", f"val_acc_{s}") > TAVAN[s]).any()) for s in SETLER}
# P_k saflığı (pseudo_denetim.json; analiz-yalnız) ve P_k etiket dağılımı
saf = {}
for k in range(5):
    pdj = json.loads((runs["H03_sifir_etiket_pl8"][k][0] / "pseudo_denetim.json").read_text(encoding="utf-8"))
    saf[k] = {s: pdj[s] for s in SETLER}
h03["pk_saflik"] = {s: dict(ort=float(np.mean([saf[k][s]["dogruluk"] for k in range(5)])),
                            sinif=[float(np.mean([saf[k][s].get(f"sinif_{c}", np.nan) for k in range(5)]))
                                   for c in range(len([x for x in saf[0][s] if x.startswith("sinif_")]))])
                    for s in SETLER}
pk_dag, yakin = {}, {}


def kelime(t):
    return set(re.findall(r"\w+", t.lower()))


for s in SETLER:
    V = [kelime(r["text"]) for r in jl(DATA / s / "val.jsonl")]
    dag = []
    mx = 0.0; n_yakin = 0
    for k in range(5):
        P = jl(DATA / s / f"pseudo_llm0_k8_seed{k}.jsonl")
        dag.append(np.bincount([p["label"] for p in P]).tolist())
        for p in P:
            w = kelime(p["text"])
            j = max((len(w & v) / max(1, len(w | v)) for v in V), default=0)
            mx = max(mx, j); n_yakin += j >= 0.8
    pk_dag[s] = dag
    yakin[s] = dict(max_jaccard=round(mx, 3), n_ge_0_8=int(n_yakin))
h03["pk_etiket_dagilim"] = pk_dag
h03["pk_val_yakin_kopya"] = yakin
# öğrenci tahmin dağılımı / recall (AG), öğretmen ham ve H01
gA = cache["agnews"]["gold"]
rec3, dag3, tv3 = [], [], []
for k in range(5):
    pr = jl(runs["H03_sifir_etiket_pl8"][k][0] / "preds_agnews.jsonl")
    p = np.array([x["pred"] for x in pr]); gg = np.array([x["gold"] for x in pr])
    rec3.append(recall(p, gg, 4)); dag3.append(np.bincount(p, minlength=4).tolist())
    tv3.append(runs["H03_sifir_etiket_pl8"][k][1]["val_tv_agnews"])
h03["ag_recall_ogrenci_ort"] = np.mean(rec3, 0).round(3).tolist()
h03["ag_tahmin_dagilim_ogrenci"] = dag3
h03["ag_tv_ogrenci"] = tv3
rec1 = [recall(np.array([x["pred"] for x in jl(runs["H01_llm_kalib_u400"][k][0] / "preds_agnews.jsonl")]), gA, 4) for k in range(5)]
h03["ag_recall_H01_ort"] = np.mean(rec1, 0).round(3).tolist()
h03["ag_recall_ogretmen_ham"] = recall(cache["agnews"]["Sv"].argmax(1), gA, 4)
recsf = []
for k in range(5):
    pr = jl(runs["baseline_setfit"][k][0] / "preds_agnews.jsonl")
    recsf.append(recall(np.array([x["pred"] for x in pr]), np.array([x["gold"] for x in pr]), 4))
h03["ag_recall_SF_ort"] = np.mean(recsf, 0).round(3).tolist()
# öğrenci-öğretmen hata örtüşmesi (AG): öğretmenin (ham) yanlış olduğu örneklerde öğrencinin doğruluğu
tw = cache["agnews"]["Sv"].argmax(1) != gA
pr0 = jl(runs["H03_sifir_etiket_pl8"][0][0] / "preds_agnews.jsonl")
assert [x["text"] for x in pr0] == [r["text"] for r in [jl(DATA / "agnews" / "val.jsonl")[i] for i in cache["agnews"]["iv"]]]
h03["ag_ogretmen_yanlis_ogrenci_dogru"] = float(np.mean([
    (np.array([x["pred"] for x in jl(runs["H03_sifir_etiket_pl8"][k][0] / "preds_agnews.jsonl")])[tw] == gA[tw]).mean()
    for k in range(5)]))
h03["ag_n_ogretmen_yanlis"] = int(tw.sum())
out["H03"] = h03
print("\n== H03", json.dumps(h03, ensure_ascii=False))

# ---------------------------------------------------------------- 6) TREC karışıklık
ad = ["desc", "ent", "abbr", "hum", "num", "loc"]
gT = cache["trec"]["gold"]


def cm(pred, gold, K=6):
    M = np.zeros((K, K), int)
    for a, b in zip(gold, pred):
        M[a, b] += 1
    return M


tr = dict(ad=ad, gold_dagilim=np.bincount(gT, minlength=6).tolist())
tr["cm_llm0"] = cm(cache["trec"]["Sv"].argmax(1), gT).tolist()
tr["cm_H01_s0"] = cm(np.array([x["pred"] for x in jl(runs["H01_llm_kalib_u400"][0][0] / "preds_trec.jsonl")]), gT).tolist()
for v, key in [("H03_sifir_etiket_pl8", "cm_H03_top5"), ("baseline_setfit", "cm_SF_top5"), ("H02_hibrit_pl8", "cm_H02_top5")]:
    M = np.zeros((6, 6), int)
    for k in range(5):
        pr = jl(runs[v][k][0] / "preds_trec.jsonl")
        M += cm(np.array([x["pred"] for x in pr]), np.array([x["gold"] for x in pr]))
    tr[key] = M.tolist()
tr["recall_llm0"] = np.round(np.diag(np.array(tr["cm_llm0"])) / np.array(tr["gold_dagilim"]), 3).tolist()
tr["recall_H03"] = np.round(np.diag(np.array(tr["cm_H03_top5"])) / (5 * np.array(tr["gold_dagilim"])), 3).tolist()
tr["recall_SF"] = np.round(np.diag(np.array(tr["cm_SF_top5"])) / (5 * np.array(tr["gold_dagilim"])), 3).tolist()
tr["recall_H01_s0"] = np.round(np.diag(np.array(tr["cm_H01_s0"])) / np.array(tr["gold_dagilim"]), 3).tolist()
tr["etiket_kutlesi"] = llm0_m.get("val_etiket_kutlesi_trec")
tr["U_ham_argmax_dagilim"] = np.bincount(cache["trec"]["Su"].argmax(1), minlength=6).tolist()
# en emin 16'nın marj aralığı: TREC'te öğretmen ne kadar 'emin'?
out["TREC"] = tr
print("\n== TREC", json.dumps(tr))

# ---------------------------------------------------------------- 7) ek: denetim alanları, TREC P_k bileşimi, tur-2 ön-hesapları
ek = {}
ek["denetim_alanlari"] = {v: [(runs[v][k][1].get("denetim_gold_dosya_erisim"), runs[v][k][1].get("denetim_test_dosya_erisim"))
                              for k in range(5)] for v in ["H01_llm_kalib_u400", "H02_hibrit_pl8", "H03_sifir_etiket_pl8"]}
# H02/H03 çalışma-anı erişim günlüğünde gold/test (pseudo_denetim ayrı süreç; eğitim sürecinde açılmamalı)
for v in ["H02_hibrit_pl8", "H03_sifir_etiket_pl8"]:
    ek[f"erisim_{v}"] = []
    for k in range(5):
        ac = json.loads((runs[v][k][0] / "dosya_erisim.json").read_text(encoding="utf-8"))["acilan_data_dosyalari"]
        ek[f"erisim_{v}"].append(dict(gold=sum("_gold" in Path(a).name for a in ac), test=sum(Path(a).name == "test.jsonl" for a in ac)))
# TREC P_k: sahte sınıf → gerçek sınıf (U gold; YALNIZ analiz, pseudo_denetim.py ile aynı statü)
ug = jl(DATA / "trec" / "unlabeled_2000_gold.jsonl")
ug_by = {norm(r["text"]): int(r["label"]) for r in ug}
M = np.zeros((6, 6), int)
for k in range(5):
    for p in jl(DATA / "trec" / f"pseudo_llm0_k8_seed{k}.jsonl"):
        M[p["label"], ug_by[norm(p["text"])]] += 1
ek["trec_pk_sahte_x_gercek_top5"] = M.tolist()   # satır: sahte etiket, sütun: gerçek
ugA = jl(DATA / "agnews" / "unlabeled_2000_gold.jsonl"); ugA_by = {norm(r["text"]): int(r["label"]) for r in ugA}
MA = np.zeros((4, 4), int)
for k in range(5):
    for p in jl(DATA / "agnews" / f"pseudo_llm0_k8_seed{k}.jsonl"):
        MA[p["label"], ugA_by[norm(p["text"])]] += 1
ek["ag_pk_sahte_x_gercek_top5"] = MA.tolist()
# fewshot örneklemleri seed'ler arası kesişim (A9 5-seed oyunun etiket bütçesi)
fs = {}
for s in SETLER:
    T = [{norm(r["text"]) for r in jl(DATA / s / f"fewshot_8_seed{k}.jsonl")} for k in range(5)]
    birlesim = set().union(*T)
    fs[s] = dict(seed_basi=[len(t) for t in T], birlesim=len(birlesim))
ek["fewshot_birlesim"] = fs
# router oracle tavanı (SF_k ya da H01_k doğruysa doğru) — yalnız tavan, eşik/seçim YOK
orc = {s: [] for s in SETLER}
for s in SETLER:
    for k in range(5):
        a = jl(runs["baseline_setfit"][k][0] / f"preds_{s}.jsonl")
        b = jl(runs["H01_llm_kalib_u400"][k][0] / f"preds_{s}.jsonl")
        assert [x["text"] for x in a] == [x["text"] for x in b]
        orc[s].append(float(np.mean([(x["pred"] == x["gold"]) or (y["pred"] == y["gold"]) for x, y in zip(a, b)])))
ek["oracle_SF_H01"] = {s: dict(ort=float(np.mean(v)), sf=float(vec("baseline_setfit", f"val_acc_{s}").mean())) for s, v in orc.items()}
ek["oracle_SF_H01_ort"] = float(np.mean([np.mean(v) for v in orc.values()]))
# H01 vs ham LLM0: örnek düzeyinde McNemar (exact binom) — LLM deterministik, seed varyansı val belirsizliğini ölçmez
mc = {}
for s in SETLER:
    mc[s] = []
    for k in range(5):
        P = jl(runs["H01_llm_kalib_u400"][k][0] / f"preds_{s}.jsonl")
        b = sum(1 for p in P if p["pred"] == p["gold"] and p["pred_ham"] != p["gold"])
        c = sum(1 for p in P if p["pred"] != p["gold"] and p["pred_ham"] == p["gold"])
        mc[s].append(dict(kazan=b, kayip=c, p=float(stats.binomtest(b, b + c).pvalue) if b + c else 1.0))
ek["H01_mcnemar_vs_ham"] = mc
out["ek"] = ek
print("\n== EK", json.dumps(ek, ensure_ascii=False))

(WS / "sonuclar" / "tahlil-tur1-veri.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=float),
                                                       encoding="utf-8")
print("\n→ sonuclar/tahlil-tur1-veri.json")
