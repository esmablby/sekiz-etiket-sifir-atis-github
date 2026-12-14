# -*- coding: utf-8 -*-
"""butce_tablosu.py — Bütçe / deney kaydı tablosu (makale için sonradan eklendi — deney-gelistirici, K6).

Girdi: runs/*/config.json (varyant, kuyruk, asama, baslangic) + runs/*/.done (rc, sure_sn, bitis). Model çağrısı yok.
Çıktı: sonuclar/butce-tablosu.csv (kuyruk × aşama satırları), sonuclar/butce-tablosu.md (faz/tur toplamları + günlük karşılaştırması).
Makine adı, kullanıcı yolu, komut/cwd alanları OKUNMAZ/YAZILMAZ.

CPU-saat tanımı: damga `sure_sn` (duvar saati). Kuyruklar `--paralel 1` ile tek makinede koştuğundan bir kuyruk içinde
Σ sure_sn ≈ kuyruk duvar saati; ayrıca kuyruk açıklığı (ilk baslangic → son bitis) verilir (bekleme/kesinti dahil).
Kullanım: $PY varyantlar/K6_makale/butce_tablosu.py
"""
import csv
import json
import re
import time
from collections import Counter, defaultdict
from datetime import datetime

import k6_ortak as ko

# Günlük bütçe sayacı (gunluk/deney-gunlugu.md §"Bütçe sayacı"), CPU-sa
GUNLUK = {"K4 tur 1": 12.48, "K4 tur 2": 6.4, "K5 test": 21.41, "K4+K5 toplam": 40.3}
GUNLUK_KUYRUK_SN = {"ALT-1 (tur1-alt1)": 20243, "tur1": 24695, "tur2-v2": 18453}


def faz(kuyruk, varyant):
    k = (kuyruk or "").lower()
    if k.startswith("k3"):
        return "K3 baseline/replikasyon"
    if k.startswith("tur1"):
        return "K4 tur 1"
    if k.startswith("tur2"):
        return "K4 tur 2"
    if k.startswith("k5-test"):
        return "K5 test"
    return "diğer/kuyruksuz"


def zaman(s):
    try:
        return datetime.fromisoformat(str(s))
    except Exception:
        return None


def main():
    t0 = time.time()
    satir, atlanan = [], []
    for d in sorted(ko.RUNS.iterdir()):
        if not d.is_dir():
            continue
        cfgp, donep = d / "config.json", d / ".done"
        if not cfgp.exists():      # koşum dizini değil (ör. runs/kuyruklar)
            atlanan.append(d.name)
            continue
        c = ko.jread(cfgp)
        dn = ko.jread(donep) if donep.exists() else None
        rc = dn.get("rc") if dn else "damga yok"
        if rc == 4294967295:
            rc = -1
        satir.append({"run": d.name, "kuyruk": c.get("kuyruk"), "asama": c.get("asama"), "varyant": c.get("varyant"),
                      "rc": rc, "sure_sn": float(dn.get("sure_sn") or 0.0) if dn else 0.0,
                      "baslangic": zaman(c.get("baslangic")), "bitis": zaman(dn.get("bitis")) if dn else None})
    # kuyruk × aşama
    grup = defaultdict(list)
    for s in satir:
        grup[(faz(s["kuyruk"], s["varyant"]), s["kuyruk"] or "—", s["asama"])].append(s)
    FAZ_SIRA = ["K3 baseline/replikasyon", "K4 tur 1", "K4 tur 2", "K5 test", "diğer/kuyruksuz"]
    anahtarlar = sorted(grup, key=lambda k: (FAZ_SIRA.index(k[0]), str(k[1]), str(k[2])))
    rows = []
    for k in anahtarlar:
        L = grup[k]
        rcs = Counter(str(s["rc"]) for s in L)
        top = sum(s["sure_sn"] for s in L)
        top_rc0 = sum(s["sure_sn"] for s in L if s["rc"] == 0)
        bas = [s["baslangic"] for s in L if s["baslangic"]]; bit = [s["bitis"] for s in L if s["bitis"]]
        acik = (max(bit) - min(bas)).total_seconds() if bas and bit else None
        vary = sorted({str(s["varyant"]) for s in L})
        rows.append({"faz": k[0], "kuyruk": k[1], "asama": k[2], "n_kosum": len(L), "n_rc0": rcs.get("0", 0),
                     "rc_dagilimi": "; ".join(f"{a}:{b}" for a, b in sorted(rcs.items())),
                     "cpu_sa_toplam": top / 3600, "cpu_sa_rc0": top_rc0 / 3600,
                     "kuyruk_acikligi_sa": (acik / 3600 if acik is not None else None),
                     "ilk_baslangic": min(bas).isoformat() if bas else "", "son_bitis": max(bit).isoformat() if bit else "",
                     "n_varyant": len(vary), "varyantlar": " ".join(vary)})
    with open(ko.SON / "butce-tablosu.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{v:.4f}" if isinstance(v, float) else ("" if v is None else v)) for k, v in r.items()})
    # faz toplamları
    FT = defaultdict(lambda: {"n": 0, "rc0": 0, "sa": 0.0, "sa_rc0": 0.0, "sa_asama": defaultdict(float), "rc": Counter()})
    for s in satir:
        F = FT[faz(s["kuyruk"], s["varyant"])]
        F["n"] += 1; F["rc0"] += int(s["rc"] == 0); F["sa"] += s["sure_sn"] / 3600
        F["sa_rc0"] += (s["sure_sn"] / 3600 if s["rc"] == 0 else 0.0); F["sa_asama"][s["asama"]] += s["sure_sn"] / 3600
        F["rc"][str(s["rc"])] += 1
    toplam_sa = sum(F["sa"] for F in FT.values())
    k4k5 = sum(FT[f]["sa"] for f in ["K4 tur 1", "K4 tur 2", "K5 test"] if f in FT)
    # günlükteki kuyruk duvar saatleriyle karşılaştırma
    def kuyruk_sn(fn):
        return sum(s["sure_sn"] for s in satir if fn(s["kuyruk"] or ""))
    kq = {"ALT-1 (tur1-alt1)": kuyruk_sn(lambda q: q.startswith("tur1-alt1")),
          "tur1": kuyruk_sn(lambda q: q == "tur1"), "tur2-v2": kuyruk_sn(lambda q: q == "tur2-v2")}
    out = ["# Bütçe / deney kaydı tablosu (makale için sonradan eklendi)\n",
           f"*Üretim: `varyantlar/K6_makale/butce_tablosu.py` · {time.strftime('%Y-%m-%d %H:%M')} · {time.time() - t0:.1f} s · "
           "deney-gelistirici (K6). Kaynak: `runs/*/config.json` (`kuyruk`, `asama`, `varyant`) + `runs/*/.done` (`rc`, `sure_sn`). "
           "CPU-sa = damga `sure_sn` (duvar saati) / 3600; tek makine, `--paralel 1`. Makine/kullanıcı bilgisi içermez.*\n",
           f"Koşum dizini (config.json taşıyan): {len(satir)}; `.done` damgalı: {sum(1 for s in satir if s['rc'] != 'damga yok')}; rc=0: "
           f"{sum(1 for s in satir if s['rc'] == 0)}. Damgasız dizinler 0 sn sayılır (süre bilinmiyor). "
           f"Koşum olmayan dizin (atlandı): {', '.join(atlanan) if atlanan else 'yok'}.\n",
           "## 1. Faz / tur toplamları\n",
           "| faz | koşum | rc=0 | rc dağılımı | CPU-sa (tüm damgalar) | CPU-sa (rc=0) | aşama 1 / 2 / 3 CPU-sa |", "|---|---|---|---|---|---|---|"]
    for f in FAZ_SIRA:
        if f not in FT:
            continue
        F = FT[f]
        out.append(f"| {f} | {F['n']} | {F['rc0']} | " + ", ".join(f"{a}:{b}" for a, b in sorted(F["rc"].items())) +
                   f" | {F['sa']:.2f} | {F['sa_rc0']:.2f} | " + " / ".join(f"{F['sa_asama'].get(a, 0.0):.2f}" for a in (1, 2, 3)) + " |")
    out.append(f"| **toplam** | {len(satir)} | {sum(F['rc0'] for F in FT.values())} | | **{toplam_sa:.2f}** | "
               f"{sum(F['sa_rc0'] for F in FT.values()):.2f} | |\n")
    out.append("## 2. Günlük bütçe sayacıyla karşılaştırma (`gunluk/deney-gunlugu.md` §Bütçe sayacı)\n")
    out.append("| kalem | günlük | bu tablo (Σ sure_sn) | fark |")
    out.append("|---|---|---|---|")
    for ad_, ref in GUNLUK.items():
        val = k4k5 if ad_ == "K4+K5 toplam" else (FT[ad_]["sa"] if ad_ in FT else 0.0)
        out.append(f"| {ad_} (CPU-sa) | {ref:.2f} | {val:.2f} | {val - ref:+.2f} |")
    for ad_, ref in GUNLUK_KUYRUK_SN.items():
        out.append(f"| {ad_} kuyruğu (s) | {ref} | {kq[ad_]:.0f} | {kq[ad_] - ref:+.0f} |")
    G5 = [s for s in satir if s["kuyruk"] in ko.k5a.GECERLI_KUYRUK and s["rc"] == 0 and s["asama"] == 3
          and str(s["varyant"]).endswith("-test")]
    k5_rc0_a3 = sum(s["sure_sn"] for s in G5) / 3600
    k5_disi = FT["K5 test"]["sa"] - k5_rc0_a3 if "K5 test" in FT else 0.0
    out.append("\nBu tablo her fazın TÜM damgalı koşumlarını (duman/ön-uçuş, yarım, yetim ve kesilmiş dahil) toplar. Günlüğün tur 2 kalemi "
               "tahmini alt kalemler (≈0.1 duman + ≈1.2 aşama 1–2 + 5.13) içerdiğinden +0.06 fark yuvarlamadır. K3 baseline/replikasyon "
               "günlük sayacının (K4'ten itibaren) dışındadır; proje toplamına eklenince bu tablonun toplamı geçerlidir.\n")
    out.append(f"**K5 etiket farkı.** Geçerli test kümesi (aşama 3, kuyruk k5-test-v2…v5, rc=0; n={len(G5)}) Σ sure_sn = "
               f"**{k5_rc0_a3:.2f} CPU-sa**. Günlükteki 21.41 değeri sayısal olarak K5 fazının TÜM damgalarının toplamına eşittir "
               f"({FT['K5 test']['sa']:.2f}); yani günlükteki '20 geçerli aşama-3 koşumu, damga toplamı 21.41' ifadesinde 21.41, 20 geçerli koşumun değil, "
               f"duman/ön-uçuş (k5-test aşama 1–2) ve yarım/kesik koşumlar dahil K5 toplamıdır (fark {k5_disi:.2f} CPU-sa). "
               "Bütçe toplamı (≈40.3) bu nedenle doğrudur; yalnız etiket düzeltilmelidir.\n")
    out.append("## 3. Kuyruk × aşama\n")
    out.append("| faz | kuyruk | aşama | koşum | rc dağılımı | CPU-sa | rc=0 CPU-sa | kuyruk açıklığı (sa) | varyant sayısı |")
    out.append("|---|---|---|---|---|---|---|---|---|")
    for r in rows:
        acik = "—" if r["kuyruk_acikligi_sa"] is None else f"{r['kuyruk_acikligi_sa']:.2f}"
        out.append(f"| {r['faz']} | {r['kuyruk']} | {r['asama']} | {r['n_kosum']} | {r['rc_dagilimi']} | {r['cpu_sa_toplam']:.2f} | "
                   f"{r['cpu_sa_rc0']:.2f} | {acik} | {r['n_varyant']} |")
    out.append("\nrc: 0 = geçerli; 96 = yetim damga; −1 (4294967295) = kesildi; 'damga yok' = `.done` yazılmamış. "
               "Kuyruk açıklığı bekleme ve kullanıcı kesintilerini içerir; CPU-sa değildir.\n")
    txt = "\n".join(out)
    assert not re.search(r"DESKTOP-|\\Users\\|/Users/", txt), "makine/kullanıcı bilgisi sızdı"
    (ko.SON / "butce-tablosu.md").write_text(txt, encoding="utf-8")
    print(f"koşum {len(satir)}, toplam {toplam_sa:.2f} sa, K4+K5 {k4k5:.2f}, K5 geçerli {k5_rc0_a3:.2f}")
    for f in FAZ_SIRA:
        if f in FT:
            print(f, FT[f]["n"], round(FT[f]["sa"], 2), dict(FT[f]["rc"]))
    print("kuyruklar:", sorted({str(s["kuyruk"]) for s in satir}))


if __name__ == "__main__":
    main()
