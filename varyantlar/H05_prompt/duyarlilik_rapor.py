# -*- coding: utf-8 -*-
"""duyarlilik_rapor.py — H05 rapor kartı analizi (model çağrısı yok): 5 şablon (v1 önbellekten + v2..v5 kuyruk tur2 aşama 3)
× 4 set, ham ve kalibre (önsel U0[:100], H01 log-ortalama ofset). E1–E5, İNCELE/KIRMIZI, sonuç sınıfı (SAĞLAM / SET-DUYARLI /
DUYARLI), v1 sırası, A1 (içerik-serbest) / A2 (uzunluk-normalize). Seçim YAPMAZ.
Kullanım: $PY varyantlar/H05_prompt/duyarlilik_rapor.py [--kuyruk tur2] [--asama 3] [--md sonuclar/h05-prompt-duyarlilik.md]
"""
import argparse
import json
import sys
from pathlib import Path
from statistics import mean, pstdev

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "llm_onbellek"))
import ortak_onbellek as oo  # noqa: E402
from ortak_onbellek import ortak  # noqa: E402

SETLER = ortak.SETLER
TAVAN = {"sst2": 0.950, "cr": 0.924, "trec": 0.974, "agnews": 0.938}
E1_SET = {"sst2": (2, 15), "cr": (2, 15), "trec": (3, 20), "agnews": (5, 30)}


def v1_olc(u_n=100):
    import numpy as np
    ob = oo.ONBELLEK_KALICI
    U0 = oo.u_alt_kume(0)[:u_n]
    r = {"ham": {}, "kal": {}, "kutle": {}, "tv_ham": {}, "tv_kal": {}, "cf": {}, "ln": {}}
    for st in SETLER:
        S, iv = oo.onbellek_oku(ob, st, "val"); Su, iu = oo.onbellek_oku(ob, st, "u2000"); Scf, _ = oo.onbellek_oku(ob, st, "icerikserbest")
        pos = {int(u): j for j, u in enumerate(iu)}
        b = Su[[pos[u] for u in U0]].mean(0)
        rows = ortak.jsonl_oku(ortak.DATA / st / "val.jsonl")
        gold = [int(rows[int(i)]["label"]) for i in iv]
        K = S.shape[1]
        ph, pk, pc = S.argmax(1), (S - b).argmax(1), (S - Scf.mean(0)).argmax(1)
        r["ham"][st] = ortak.metrikler(gold, list(ph), K)[0]
        r["kal"][st] = ortak.metrikler(gold, list(pk), K)[0]
        r["cf"][st] = ortak.metrikler(gold, list(pc), K)[0]
        r["ln"][st] = r["ham"][st]                      # v1'de tüm etiketler tek jeton
        r["kutle"][st] = float(np.exp(S).sum(1).mean())
        r["tv_ham"][st] = oo.tv_mesafe(list(ph), gold, K); r["tv_kal"][st] = oo.tv_mesafe(list(pk), gold, K)
    return r


def run_olc(m):
    return {"ham": {s: m[f"val_acc_{s}"] for s in SETLER}, "kal": {s: m[f"kal_val_acc_{s}"] for s in SETLER},
            "kutle": {s: m[f"val_etiket_kutlesi_{s}"] for s in SETLER}, "tv_ham": {s: m[f"val_tv_ham_{s}"] for s in SETLER},
            "tv_kal": {s: m[f"val_tv_kal_{s}"] for s in SETLER}, "cf": {s: m[f"abl_icerikserbest_val_acc_{s}"] for s in SETLER},
            "ln": {s: m[f"abl_uzunluk_norm_val_acc_{s}"] for s in SETLER}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kuyruk", default="tur2"); ap.add_argument("--asama", type=int, default=3)
    ap.add_argument("--md", default=str(ortak.WS / "sonuclar" / "h05-prompt-duyarlilik.md"))
    a = ap.parse_args()
    T = {"v1": ("önbellek llm0 (baseline_llm0 / alt1)", v1_olc())}
    for d in sorted((ortak.WS / "runs").glob("*_H05_prompt_v*_s0")):
        c = json.loads((d / "config.json").read_text(encoding="utf-8"))
        if c.get("kuyruk") != a.kuyruk or int(c.get("asama", 3)) != a.asama or not (d / ".done").exists():
            continue
        if json.loads((d / ".done").read_text(encoding="utf-8")).get("rc") != 0:
            continue
        v = c["varyant"].replace("H05_prompt_", "")
        if v.startswith("v1"):
            continue
        T[v] = (d.name, run_olc(json.loads((d / "metrics.json").read_text(encoding="utf-8"))))
    sf_runs = [oo.EBEVEYN_SF[k] for k in range(5)]
    SF = {s: mean(json.loads((ortak.WS / "runs" / r / "metrics.json").read_text(encoding="utf-8"))[f"val_acc_{s}"] for r in sf_runs) for s in SETLER}
    SF_ORT = mean(SF.values())
    vs = sorted(T)
    ort = lambda d: mean(d[s] for s in SETLER)  # noqa: E731
    L = [f"# H05 — prompt/verbalizer duyarlılığı (rapor kartı) · {len(vs)} şablon", "",
         f"Kaynak: v1 = `onbellek/llm0` (U0[:100] önseli ile yeniden kalibre); diğerleri kuyruk `{a.kuyruk}` aşama {a.asama}. "
         "Seçim yapılmaz; LLM kolunun referansı v1 kalır.", "",
         "| şablon | run | ham ort | kal ort | " + " | ".join(f"{s} ham/kal" for s in SETLER) + " | min kütle |", "|---|---|---|---|" + "---|" * (len(SETLER) + 1)]
    for v in vs:
        r = T[v][1]
        L.append(f"| {v} | `{T[v][0]}` | {ort(r['ham']):.4f} | {ort(r['kal']):.4f} | "
                 + " | ".join(f"{r['ham'][s]:.3f}/{r['kal'][s]:.3f}" for s in SETLER) + f" | {min(r['kutle'].values()):.3f} |")
    L.append(f"| SF (5 seed) | — | {SF_ORT:.4f} | — | " + " | ".join(f"{SF[s]:.3f}" for s in SETLER) + " | — |")
    if len(vs) < 2:
        Path(a.md).write_text("\n".join(L) + "\n", encoding="utf-8"); print("\n".join(L)); return
    ham_o = [ort(T[v][1]["ham"]) for v in vs]; kal_o = [ort(T[v][1]["kal"]) for v in vs]
    e1 = 100 * (max(ham_o) - min(ham_o))
    e1_set = {s: 100 * (max(T[v][1]["ham"][s] for v in vs) - min(T[v][1]["ham"][s] for v in vs)) for s in SETLER}
    kal_set = {s: 100 * (max(T[v][1]["kal"][s] for v in vs) - min(T[v][1]["kal"][s] for v in vs)) for s in SETLER}
    e2 = pstdev(kal_o) < pstdev(ham_o)
    e2_set = sum(1 for s in SETLER if pstdev([T[v][1]["kal"][s] for v in vs]) < pstdev([T[v][1]["ham"][s] for v in vs]))
    e3_ort = sum(1 for x in kal_o if SF_ORT > x)
    e3_set = {s: sum(1 for v in vs if SF[s] > T[v][1]["kal"][s]) for s in SETLER}
    sirali = sorted(vs, key=lambda v: -ort(T[v][1]["kal"]))
    v1_sira = sirali.index("v1") + 1
    L += ["", "## Ön-kayıtlı beklentiler", "",
          f"- **E1** ham val_acc_ort max−min = {e1:.2f} puan (beklenen [3, 15]) → {'TUTTU' if 3 <= e1 <= 15 else 'TUTMADI'}; set bazında: "
          + ", ".join(f"{s} {e1_set[s]:.1f} {'✓' if E1_SET[s][0] <= e1_set[s] <= E1_SET[s][1] else '✗'} {list(E1_SET[s])}" for s in SETLER),
          f"- **E2** std(kal ort) {100*pstdev(kal_o):.2f} < std(ham ort) {100*pstdev(ham_o):.2f} → {'TUTTU' if e2 else 'TUTMADI'}; set düzeyinde {e2_set}/4 (beklenen ≥3). Kalibre max−min: "
          + ", ".join(f"{s} {kal_set[s]:.1f}" for s in SETLER),
          f"- **E3** SF ({SF_ORT:.4f}) > LLM-kal ort: {e3_ort}/{len(vs)} şablon; set düzeyinde SF > LLM-kal: "
          + ", ".join(f"{s} {e3_set[s]}/{len(vs)}" for s in SETLER) + " (beklenen TREC ve CR tam, SST-2/AG'de en az bir dönüş)",
          (f"- **E4** v3 AG ham TV = {T['v3'][1]['tv_ham']['agnews']:.3f} vs v1 {T['v1'][1]['tv_ham']['agnews']:.3f} → "
           f"{'TUTTU' if T['v3'][1]['tv_ham']['agnews'] < T['v1'][1]['tv_ham']['agnews'] else 'TUTMADI'}") if "v3" in T else "- **E4** v3 yok",
          "- **E5** TREC etiket kütlesi: " + ", ".join(f"{v} {T[v][1]['kutle']['trec']:.3f}" for v in vs),
          f"- v1 kalibre sırası: {v1_sira}/{len(vs)} (sıra: {', '.join(sirali)})"]
    inc = [f"{v} {k} {ort(T[v][1][k]):.4f}" for v in vs for k in ("ham", "kal") if ort(T[v][1][k]) > 0.894]
    inc2 = [s for s in SETLER if e1_set[s] > 50]
    inc3 = all(e1_set[s] < 1.0 for s in SETLER)
    kir = [f"{v} {k} {s} {T[v][1][k][s]:.3f}" for v in vs for k in ("ham", "kal") for s in SETLER if T[v][1][k][s] > TAVAN[s]]
    L += ["", "## İNCELE / KIRMIZI", f"- (1) ort > 0.894: {inc or 'yok'}; (2) set ham max−min > 50: {inc2 or 'yok'}; "
          f"(3) tüm setlerde ham max−min < 1.0: {'EVET' if inc3 else 'hayır'}; KIRMIZI tam-FT aşımı: {kir or 'yok'}"]
    duyarli = any(x >= SF_ORT for x in kal_o)
    saglam = (e3_ort == len(vs)) and all(e3_set[s] == len(vs) for s in SETLER)
    sinif = "DUYARLI" if duyarli else ("SAĞLAM" if saglam else "SET-DUYARLI")
    # Kart: SAĞLAM = ort n/n ve TREC+CR n/n; SET-DUYARLI = ort n/n ama en az bir sette en az bir şablonda dönüş.
    # İki tanım SST-2/AG dönüşünde örtüşür; kart E3 bu durumu SET-DUYARLI saydığından öncelik: DUYARLI > SET-DUYARLI > SAĞLAM.
    literal_saglam = (e3_ort == len(vs)) and e3_set["trec"] == len(vs) and e3_set["cr"] == len(vs)
    L += ["", f"## Sonuç sınıfı (betik): **{sinif}**" + ("" if len(vs) == 5 else f" (UYARI: {len(vs)} şablon, kart 5 bekler)"),
          f"- girdiler: bir şablonda kal ort ≥ SF ort → {duyarli}; hiçbir set×şablonda dönüş yok → {saglam}; "
          f"kartın SAĞLAM metni (ort + TREC + CR tam) → {literal_saglam} (öncelik DUYARLI > SET-DUYARLI > SAĞLAM; E3 notu)",
          "", "## Ablasyonlar (A1 içerik-serbest önsel, A2 uzunluk-normalize ham)", "", "| şablon | kal (U0[:100]) | A1 içerik-serbest | A2 uzunluk-norm ham |", "|---|---|---|---|"]
    for v in vs:
        r = T[v][1]
        L.append(f"| {v} | {ort(r['kal']):.4f} | {ort(r['cf']):.4f} | {ort(r['ln']):.4f} |")
    L += ["", "## TV mesafesi (ham / kal)", "", "| şablon | " + " | ".join(SETLER) + " |", "|---|" + "---|" * len(SETLER)]
    for v in vs:
        r = T[v][1]
        L.append(f"| {v} | " + " | ".join(f"{r['tv_ham'][s]:.3f}/{r['tv_kal'][s]:.3f}" for s in SETLER) + " |")
    md = "\n".join(L) + "\n"
    Path(a.md).write_text(md, encoding="utf-8"); print(md)


if __name__ == "__main__":
    main()
