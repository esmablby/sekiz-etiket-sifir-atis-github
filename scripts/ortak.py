# -*- coding: utf-8 -*-
"""ortak.py — K3 baseline betiklerinin (rakip_kos.py, llm_zeroshot.py) paylaştığı yardımcılar:
ortam varsayılanları, veri okuma, TEST KİLİDİ, metrik hesabı, metrics.json / preds / progress yazımı."""
import json
import math
import os
import platform
import sys
from pathlib import Path

WS = Path(__file__).resolve().parents[1]
DATA = WS / "data"
SETLER = ["sst2", "cr", "trec", "agnews"]
CIHAZ = "cpu / i7-1165G7"


def ortam_varsayilanlari():
    """kuyruk/kosum ortam değişkenlerini aktarmasa bile model önbelleği doğru yerde aransın."""
    la = os.environ.get("LOCALAPPDATA", str(Path.home() / "AppData" / "Local"))
    os.environ.setdefault("HF_HOME", str(Path(la) / "dz" / "1-9" / "hf_cache"))
    os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
    os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
    os.environ.setdefault("HF_HUB_OFFLINE", "1")          # modeller önbellekte, sabit revizyon; ağ yok
    os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
    os.environ.setdefault("PYTHONIOENCODING", "utf-8")
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)
    except Exception:
        pass


def test_kilidi(split: str, varyant: str):
    """TEST KİLİTLİ (sözleşme M4/D1): --split test yalnız varyant adı '-test' ile bitiyorsa."""
    if split not in ("val", "test"):
        raise SystemExit(f"HATA: bilinmeyen split {split!r} (val|test)")
    if split == "test" and not (varyant or "").endswith("-test"):
        raise SystemExit("HATA: TEST KİLİTLİ — --split test yalnız --varyant '<ad>-test' ile (K5) izinli.")


def run_dir(out: str) -> Path:
    p = Path(out)
    if p.suffix.lower() == ".json":
        p = p.parent
    p.mkdir(parents=True, exist_ok=True)
    return p


def jsonl_oku(yol: Path):
    with open(yol, encoding="utf-8") as f:
        return [json.loads(s) for s in f if s.strip()]


def etiketler(st: str):
    d = json.loads((DATA / st / "labels.json").read_text(encoding="utf-8"))
    return [d[str(i)] for i in range(len(d))]


def degerlendirme_verisi(st: str, split: str, limit):
    """Değerlendirme kümesi. limit>0 ise sınıf-tabakalı, seed=1234 sabit alt küme (en büyük kalan kotası).
    Dosya sırasına GÜVENİLMEZ: CR val etikete göre sıralı (ilk 100 = tek sınıf) — k3-baseline aşama 2 ihlali."""
    import random
    rows = jsonl_oku(DATA / st / f"{split}.jsonl")
    if limit and 0 < limit < len(rows):
        sinif = sorted({int(r["label"]) for r in rows})
        grup = {c: [i for i, r in enumerate(rows) if int(r["label"]) == c] for c in sinif}
        tam = {c: limit * len(grup[c]) / len(rows) for c in sinif}
        kota = {c: int(tam[c]) for c in sinif}
        for c in sorted(sinif, key=lambda c: (-(tam[c] - kota[c]), c))[: limit - sum(kota.values())]:
            kota[c] += 1
        rng = random.Random(1234)
        secilen = []
        for c in sinif:
            idx = list(grup[c])
            rng.shuffle(idx)
            secilen.extend(idx[: kota[c]])
        rng.shuffle(secilen)
        rows = [rows[i] for i in secilen]
    return [r["text"] for r in rows], [int(r["label"]) for r in rows]


def metrikler(gold, pred, n_sinif):
    n = len(gold)
    acc = sum(int(g == p) for g, p in zip(gold, pred)) / max(1, n)
    f1s, sinif_acc = [], []
    for c in range(n_sinif):
        tp = sum(1 for g, p in zip(gold, pred) if g == c and p == c)
        fp = sum(1 for g, p in zip(gold, pred) if g != c and p == c)
        fn = sum(1 for g, p in zip(gold, pred) if g == c and p != c)
        pr = tp / (tp + fp) if tp + fp else 0.0
        rc = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * pr * rc / (pr + rc) if pr + rc else 0.0
        if tp + fn > 0:                          # yalnız değerlendirme kümesinde bulunan sınıflar (sklearn ile aynı: labels=gözlenenler)
            f1s.append(f1)
        sinif_acc.append(rc if tp + fn else float("nan"))
    f1m = sum(f1s) / max(1, len(f1s))
    # tahmin dağılımı: normalize entropi ve çoğunluk sınıfı oranı (etiket yanlılığı göstergesi)
    say = [sum(1 for p in pred if p == c) for c in range(n_sinif)]
    ps = [s / max(1, n) for s in say]
    ent = -sum(p * math.log(p) for p in ps if p > 0) / math.log(n_sinif)
    return acc, f1m, sinif_acc, ent, max(ps)


def preds_yaz(rd: Path, st: str, texts, gold, pred, skorlar, etiket_adlari):
    with open(rd / f"preds_{st}.jsonl", "w", encoding="utf-8") as f:
        for t, g, p, s in zip(texts, gold, pred, skorlar):
            f.write(json.dumps({"text": t, "gold": g, "gold_ad": etiket_adlari[g], "pred": p,
                                "pred_ad": etiket_adlari[p], "skorlar": [round(float(x), 6) for x in s]},
                               ensure_ascii=False) + "\n")


def atomik_json(yol: Path, d: dict):
    tmp = yol.with_suffix(yol.suffix + ".tmp")
    tmp.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, yol)


def progress(rd: Path, **kw):
    try:
        atomik_json(rd / "progress.json", kw)
    except OSError:
        pass


SANS = {"sst2": 0.5, "cr": 0.5, "trec": 1 / 6, "agnews": 0.25}


def ortalama_ekle(m: dict, setler):
    m["val_acc_ort"] = sum(m[f"val_acc_{s}"] for s in setler) / len(setler)
    m["val_f1macro_ort"] = sum(m[f"val_f1macro_{s}"] for s in setler) / len(setler)


def makine():
    return f"{platform.node()} / {platform.processor()}"
