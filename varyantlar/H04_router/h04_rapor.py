# -*- coding: utf-8 -*-
"""h04_rapor.py — H04 aşama-3 koşumlarından (kuyruk tur2-h04-v2) özet: seed-başı Δ, öldürme kuralı (i)/(ii) sayıları
(karar DEĞİL), ablasyonlar A1–A6, yanlış-seçim tablosu, maliyet. Yalnız metrics.json okur (preds/gold okumaz).
Kullanım: $PY varyantlar/H04_router/h04_rapor.py [--kuyruk tur2-h04-v2] [--md sonuclar/h04-router.md]
"""
import argparse
import json
import math
import sys
from pathlib import Path
from statistics import mean, stdev

WS = Path(__file__).resolve().parents[2]
SETLER = ["sst2", "cr", "trec", "agnews"]
sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def yukle(kuyruk, varyant="H04_router_q10", asama=3):
    out = {}
    for d in sorted((WS / "runs").glob(f"*_{varyant}_s*")):
        c = json.loads((d / "config.json").read_text(encoding="utf-8"))
        if c.get("kuyruk") != kuyruk or int(c.get("asama", 3)) != asama or not (d / ".done").exists():
            continue
        j = json.loads((d / ".done").read_text(encoding="utf-8"))
        if j.get("rc") == 0:
            out[int(c["seed"])] = (d.name, json.loads((d / "metrics.json").read_text(encoding="utf-8")))
    return out


def ms(xs):
    return f"{mean(xs):.4f} ± {stdev(xs):.4f}" if len(xs) > 1 else f"{xs[0]:.4f}"


def pp(x):
    return f"{100 * x:+.2f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kuyruk", default="tur2-h04-v2")
    ap.add_argument("--md", default=str(WS / "sonuclar" / "h04-router.md"))
    a = ap.parse_args()
    R = yukle(a.kuyruk)
    ks = sorted(R)
    M = {k: R[k][1] for k in ks}
    L = [f"# H04 — güven-kaskadı router (q=0.10, etiketsiz) · ölçüm raporu",
         "", f"Kaynak: `runs/*_H04_router_q10_s{{0..4}}` (kuyruk `{a.kuyruk}`, aşama 3), betik `varyantlar/H04_router/h04_rapor.py`. "
         "Karar bu raporda VERİLMEZ (tahlilci/şef). Tüm sayılar validation; test açılmadı.", ""]
    L += ["## 1. Ana sonuç (seed-eşli, Δ_k = H04_k − SF_k, val_acc_ort)", "",
          "| k | run | SF_k | H04_k | Δ_k (puan) | oracle_k | boşluk yakalama | LLM_k (H01) |", "|---|---|---|---|---|---|---|---|"]
    for k in ks:
        m = M[k]
        L.append(f"| {k} | `{R[k][0]}` | {m['sf_val_acc_ort']:.4f} | {m['val_acc_ort']:.4f} | {pp(m['h04_delta_ort'])} | "
                 f"{m['oracle_val_acc_ort']:.4f} | {m['router_oracle_bosluk_yakalama']:+.3f} | {m['llm_val_acc_ort']:.4f} |")
    d = [M[k]["h04_delta_ort"] for k in ks]
    sf = [M[k]["sf_val_acc_ort"] for k in ks]; h = [M[k]["val_acc_ort"] for k in ks]
    tstat = mean(d) / (stdev(d) / math.sqrt(len(d))) if len(d) > 1 and stdev(d) > 0 else float("nan")
    try:
        from scipy import stats
        p = float(stats.ttest_rel(h, sf).pvalue); w = float(stats.wilcoxon(h, sf).pvalue)
    except Exception:
        p = w = float("nan")
    L += ["", f"- H04 val_acc_ort **{ms(h)}** (n={len(h)}) · SF {ms(sf)} · **ort Δ = {pp(mean(d))} puan** "
          f"(std {100*stdev(d):.2f}; eşli t={tstat:.2f}, p={p:.3f}; Wilcoxon p={w:.3f})",
          f"- Öldürme kuralı girdileri (karar değil): (i) ort Δ = {mean(d):+.4f} vs eşik +0.005 → "
          f"{'≤ eşik' if mean(d) <= 0.005 else '> eşik'}; (ii) Δ_k ≤ 0 olan seed: {sum(1 for x in d if x <= 0)}/5 (eşik ≥3/5); "
          f"(iii) altyapı: q=0/q=1 özdeşlik tüm k'da {'GEÇTİ' if all(M[k]['denetim_iii_gecti'] == 1 for k in ks) else 'BAŞARISIZ'} "
          f"(max |q0−SF| = {max(M[k]['denetim_q0_sf_fark'] for k in ks):.1e}, max |q1−H01| = {max(M[k]['denetim_q1_h01_fark'] for k in ks):.1e}).",
          f"- Beklenen (kart): ort Δ +0.2…+1.4 (merkez +0.6). İNCELE/KIRMIZI eşikleri: oracle ihlali "
          f"{sum(M[k]['denetim_oracle_ihlal'] for k in ks)}, sağlık bandı ihlali {sum(M[k]['denetim_saglik_bandi_ihlal'] for k in ks)}, "
          f"max seed-başı set Δ {pp(max(M[k][f'h04_delta_{s}'] for k in ks for s in SETLER))} (İNCELE > +8.0).", ""]
    L += ["## 2. Set bazında (seed ortalaması)", "",
          "| set | SF | H04 | Δ ort (puan) | Δ_k (s0..s4) | kart beklentisi | oracle | eşik t (s0..s4) |", "|---|---|---|---|---|---|---|---|"]
    bek = {"sst2": "+0.3…+1.5", "cr": "−1.0…+0.3", "trec": "−0.5…+0.7", "agnews": "+0.5…+3.0"}
    for s in SETLER:
        L.append(f"| {s} | {mean(M[k][f'sf_val_acc_{s}'] for k in ks):.4f} | {mean(M[k][f'val_acc_{s}'] for k in ks):.4f} | "
                 f"{pp(mean(M[k][f'h04_delta_{s}'] for k in ks))} | {', '.join(pp(M[k][f'h04_delta_{s}']) for k in ks)} | {bek[s]} | "
                 f"{mean(M[k][f'oracle_val_acc_{s}'] for k in ks):.4f} | {', '.join('%.3f' % M[k]['router_esik_' + s] for k in ks)} |")
    L += ["", "## 3. Yanlış-seçim tablosu (devredilen örnekler, 5 seed toplamı)", "",
          "| set | devir (5×) | SF✓L✓ | SF✓L✗ (zararlı) | SF✗L✓ (yararlı) | SF✗L✗ | isabet = yararlı/(yararlı+zararlı) | dilimde SF acc | dilimde LLM acc | LLM≠SF |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for s in SETLER:
        t = {c: sum(M[k][f"router_devir_{s}_{c}"] for k in ks) for c in ("sf1_l1", "sf1_l0_zararli", "sf0_l1_yararli", "sf0_l0")}
        n = sum(t.values()); yz = t["sf0_l1_yararli"] + t["sf1_l0_zararli"]
        L.append(f"| {s} | {n} | {t['sf1_l1']} | {t['sf1_l0_zararli']} | {t['sf0_l1_yararli']} | {t['sf0_l0']} | "
                 f"{t['sf0_l1_yararli'] / yz if yz else float('nan'):.3f} | {(t['sf1_l1'] + t['sf1_l0_zararli']) / n:.3f} | "
                 f"{(t['sf1_l1'] + t['sf0_l1_yararli']) / n:.3f} | {sum(M[k][f'router_degisen_tahmin_n_{s}'] for k in ks)} |")
    L += ["", "Eşik sınırında eşit skor (SF skorları 6 haneye yuvarlı): "
          + "; ".join(f"{s} " + "/".join(f"{M[k][f'router_esik_esit_skor_{s}']}:{M[k][f'router_esik_esit_disarida_{s}']}" for k in ks) for s in SETLER)
          + " (eşit toplam:dışarıda kalan, s0..s4).", ""]
    # ablasyonlar
    def ab(key):
        return [M[k][key] for k in ks]

    L += ["## 4. Ablasyonlar (ön-kayıtlı; seçimde kullanılmaz)", "",
          "| kol | val_acc_ort (ort ± std) | Δ vs SF (puan) | SST-2 | CR | TREC | AG | not |", "|---|---|---|---|---|---|---|---|"]

    def satir(ad, key, not_=""):
        v = ab(f"{key}_val_acc_ort")
        L.append(f"| {ad} | {ms(v)} | {pp(mean(v) - mean(sf))} | "
                 + " | ".join(f"{mean(M[k][f'{key}_val_acc_{s}'] for k in ks):.4f}" for s in SETLER) + f" | {not_} |")
    L.append(f"| SF (ebeveyn) | {ms(sf)} | +0.00 | " + " | ".join(f"{mean(M[k][f'sf_val_acc_{s}'] for k in ks):.4f}" for s in SETLER) + " | |")
    L.append(f"| **H04 ana (q=0.10, kalibre H01_k)** | {ms(h)} | {pp(mean(h) - mean(sf))} | "
             + " | ".join(f"{mean(M[k][f'val_acc_{s}'] for k in ks):.4f}" for s in SETLER) + " | LLM çağrı oranı 0.10 |")
    satir("A1 ham LLM0 bileşeni, q=0.10", "abl_ham_q10", "kalibrasyonun router'a katkısı")
    satir("A3 yüzdelik-karşılaştırma (parametresiz)", "abl_yuzdelik", "LLM %100 çağrılır")
    satir("A5 önsel U2000 (deterministik), q=0.10", "abl_u2000_q10", "eşleşme duyarlılığı")
    satir("A4 etiketli-dev referansı (2-kat, 20 bölme)", "abl_etiketli_dev", "**8 etiket önermesi DIŞI, leaderboard'a girmez**")
    satir("A6 oracle (SF_k ∨ H01_k)", "oracle", "tavan")
    satir("ref: LLM-kal tek başına (H01_k)", "abl_kal_llm_tek", "")
    satir("ref: LLM ham tek başına", "abl_ham_llm_tek", "")
    satir("ref: LLM U2000 tek başına", "abl_u2000_llm_tek", "")
    L += ["", f"- A3: ayrışan örnek (LLM-kal ≠ SF) ort/set: " + ", ".join(
        f"{s} {mean(M[k][f'abl_yuzdelik_ayrisma_{s}'] for k in ks):.1f} (LLM seçilen {mean(M[k][f'abl_yuzdelik_llm_secim_{s}'] for k in ks):.1f})" for s in SETLER),
          f"- A4: seçilen q ortalaması: " + ", ".join(f"{s} {mean(M[k][f'abl_etiketli_dev_q_ort_{s}'] for k in ks):.3f}" for s in SETLER)
          + f"; seçim başına kullanılan etiket ≈ " + ", ".join(f"{s} {M[ks[0]][f'abl_etiketli_dev_n_etiket_{s}']:.0f}" for s in SETLER)
          + " (her yarım için; iki kat → val'in tamamı etiketli kullanılır).", ""]
    L += ["### A2 kapsama eğrisi (val_acc_ort, 5 seed ort; Δ vs SF puan)", "",
          "| q | kalibre bileşen | Δ | ham bileşen | Δ |", "|---|---|---|---|---|"]
    L.append(f"| 0.00 | {mean(sf):.4f} | +0.00 | {mean(sf):.4f} | +0.00 |")
    for q in (5, 10, 15, 20, 25, 30, 40, 50, 100):
        vk, vh = mean(ab(f"abl_egri_kal_q{q:03d}_val_acc_ort")), mean(ab(f"abl_egri_ham_q{q:03d}_val_acc_ort"))
        L.append(f"| {q/100:.2f} | {vk:.4f} | {pp(vk - mean(sf))} | {vh:.4f} | {pp(vh - mean(sf))} |")
    L += ["", "Set bazında kalibre eğri (Δ puan, 5 seed ort):", "", "| q | " + " | ".join(SETLER) + " |", "|---|---|---|---|---|"]
    for q in (5, 10, 15, 20, 25, 30, 40, 50, 100):
        L.append(f"| {q/100:.2f} | " + " | ".join(
            pp(mean(M[k][f'abl_egri_kal_q{q:03d}_val_acc_{s}'] - M[k][f'sf_val_acc_{s}'] for k in ks)) for s in SETLER) + " |")
    # kalibrasyon / dağılım
    L += ["", "## 5. Kalibrasyon ve tahmin dağılımı (5 seed ort; yön ön-kayıtlı değil)", "",
          "| set | ECE SF | ECE H04 | TV SF | TV H04 |", "|---|---|---|---|---|"]
    for s in SETLER:
        L.append(f"| {s} | {mean(ab(f'sf_val_ece_{s}')):.4f} | {mean(ab(f'val_ece_{s}')):.4f} | {mean(ab(f'sf_val_tv_{s}')):.4f} | {mean(ab(f'val_tv_{s}')):.4f} |")
    # alt grup
    sfm = {k: json.loads((WS / "runs" / M[k]["sf_run"] / "metrics.json").read_text(encoding="utf-8")) for k in ks}
    L += ["", "### Alt grup recall (5 seed ort)", "", "| sınıf | SF | H04 | Δ (puan) |", "|---|---|---|---|"]
    for g in M[ks[0]]["alt_grup"]:
        a_ = mean(M[k]["alt_grup"][g] for k in ks); b_ = mean(sfm[k]["alt_grup"][g] for k in ks)
        L.append(f"| {g} | {b_:.4f} | {a_:.4f} | {pp(a_ - b_)} |")
    # maliyet
    L += ["", "## 6. Maliyet (M7; ebeveyn metrics'lerinden, ms/örnek, CPU i7-1165G7)", "",
          "| set | SF | LLM-tek (H01/LLM0) | H04 router = SF + 0.10×LLM | router / LLM-tek | A3 (SF + LLM) |", "|---|---|---|---|---|---|"]
    for s in SETLER:
        a_, b_, c_ = mean(ab(f"sf_ornek_basina_ms_{s}")), mean(ab(f"llm_ornek_basina_ms_{s}")), mean(ab(f"router_ornek_basina_ms_{s}"))
        L.append(f"| {s} | {a_:.1f} | {b_:.1f} | {c_:.1f} | {c_ / b_:.3f} | {mean(ab(f'abl_yuzdelik_ornek_basina_ms_{s}')):.1f} |")
    L += ["", f"- LLM çağrı oranı {M[ks[0]]['router_llm_cagri_orani']}; tek seferlik kalibrasyon: set başına {M[ks[0]]['router_kalib_tek_sefer_llm_cagri_set_basi']} "
          f"LLM çağrısı (U_k), toplam ≈ {M[ks[0]]['router_kalib_tek_sefer_sn']:.0f} s (4 set). Son-işlem süresi/koşum ≈ "
          f"{mean(ab('son_islem_sure_sn')):.2f} s. Yeni LLM/SF çıkarımı yapılmadı.",
          f"- LLM bileşeni statüsü: {M[ks[0]]['llm_bilesen_statusu']}.", ""]
    md = "\n".join(L) + "\n"
    Path(a.md).write_text(md, encoding="utf-8")
    print(md)


if __name__ == "__main__":
    main()
