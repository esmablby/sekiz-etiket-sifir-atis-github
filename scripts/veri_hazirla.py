# -*- coding: utf-8 -*-
"""K2 Veri hazirlama -- Konu 1.9 (SetFit 8-shot vs sifir-atis LLM).

Tek komut (PowerShell, WS kokunden):
    $env:HF_HOME = "$env:LOCALAPPDATA\\dz\\1-9\\hf_cache"; $env:PYTHONIOENCODING = "utf-8"
    & "$env:LOCALAPPDATA\\dz\\1-9\\.venv\\Scripts\\python.exe" -I scripts\\veri_hazirla.py
Yeniden-uretim kontrolu (dosya yazmaz, data_manifest.json'daki hash'lerle karsilastirir):
    & $PY -I scripts\\veri_hazirla.py --kontrol

Ne yapar
1. Ham dosyalari HF Hub'dan *sabit commit*'te indirir (hf_hub_download, HF_HOME onbellegi);
   LFS dosyalarinda resmi sha256 (LFS oid) ile dogrular, uyusmazsa durur.
2. Test = resmi test (KILITLI; yalniz yazilir/istatistik alinir, hicbir islem yapilmaz).
3. Train temizligi (yalniz train tarafinda): normalize metni (lower+strip) test'te bulunanlar
   cikarilir; train-ici tekrarlar ilk gorulen tutulur; etiket catismali tekrar gruplari tamamen
   cikarilir. (SST-2 icin: resmi dev dosyasi hicbir yerde kullanilmaz, yalniz sizinti raporlanir.)
4. Validation = temiz train'den sinif-tabakali, seed=1234, n = min(500, max(300, round(0.10*N))).
5. train_pool = temiz train - val.
6. 8-shot: seed 0..4, SetFit `sample_dataset` mantigi (seed'li karistir -> her siniftan ilk 8
   -> seed'li karistir), train_pool'dan.
7. unlabeled_2000: train_pool - (tum 8-shot orneklemlerinin birlesimi) icinden seed=1234 ile 2000
   ornek; etiketler gizli (label=-1), gercek etiketler ayri dosyada (yalniz pseudo-label kalitesi
   olcumu icin).
8. Sizinti denetimi (normalize metin cakismasi), sha256 + satir sayisi + sinif dagilimi,
   data_manifest.json + data_manifest.md uretir.

Tum dosyalar UTF-8, LF satir sonu, json.dumps(ensure_ascii=False, sort_keys=False) ile yazilir;
ayni commit + ayni betik -> ayni byte'lar -> ayni sha256.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import hashlib
import json
import os
import platform
import random
import sys
from collections import Counter
from pathlib import Path

# --- Ortam: HF onbellegi OneDrive DISINDA (env/KURULUM.md) ---------------------------------
_DEFAULT_HF_HOME = os.path.join(os.environ.get("LOCALAPPDATA", ""), "dz", "1-9", "hf_cache")
if not os.environ.get("HF_HOME"):
    os.environ["HF_HOME"] = _DEFAULT_HF_HOME

WS = Path(__file__).resolve().parents[1]
DATA = WS / "data"

# --- Sabit protokol parametreleri ----------------------------------------------------------
VAL_SEED = 1234
UNL_SEED = 1234
FEWSHOT_SEEDS = [0, 1, 2, 3, 4]
K_SHOT = 8
VAL_MAX, VAL_MIN, VAL_FRAC = 500, 300, 0.10
N_UNL = 2000

# --- Veri setleri (HF id + sabit commit + resmi LFS sha256) --------------------------------
# Commit'ler ve LFS oid'leri 2026-10-18'de HF API'den (api/datasets/<id>, raw/main/<dosya>)
# okunmustur. CR dosyalari LFS degildir -> resmi sha256 yok (yalniz olculur).
DATASETS = {
    "sst2": {
        "repo": "SetFit/sst2",
        "revision": "00ea8ccb7a54b4e3780a3e51aa3f80361ff849c0",
        "files": {"train": "train.jsonl", "dev": "dev.jsonl", "test": "test.jsonl"},
        "official_sha256": {
            "train": "7a4b1cfdd65be1dc48339404db86528bb2427e1d8772860ef838b76b8c38c4a8",
            "dev": "573c3ed18d96aa0a79a6e5980a544b80543317a319f18bd4f1660c16b2f6b939",
            "test": "08c1dbec23b2a6f5752158463da7e31b4376cb51997ef63a95abd75f0a29f67e",
        },
        "official_bytes": {"train": 1071431, "dev": 136292, "test": 281037},
        "hf_rows": {"train": 6920, "dev": 872, "test": 1821},  # datasets-server /size
        "label_field": "label",
        "label_text_field": "label_text",
        "label_names_fallback": {0: "negative", 1: "positive"},
        "literature_test": 1821,
        "literature_note": "SST-2 cumle duzeyi (SentEval/SST) test=1821; GLUE SST-2 dev=872 "
                           "(GLUE test etiketsiz). SetFit makalesinde SST-2 'gelistirme' setidir.",
        "license": "HF kartlari (SetFit/sst2, stanfordnlp/sst2): lisans 'unknown'. Kaynak: Stanford "
                   "Sentiment Treebank (Socher vd. 2013, EMNLP). Ticari kullanim icin acik lisans "
                   "yok; akademik arastirma kullanimi + atif.",
        "citation": "Socher vd. 2013, Recursive Deep Models for Semantic Compositionality Over a "
                    "Sentiment Treebank, EMNLP.",
    },
    "cr": {
        "repo": "SetFit/SentEval-CR",
        "revision": "c9ccf96a8fea3c88f5573b8a11228e0122a3c7cc",
        "files": {"train": "train.jsonl", "test": "test.jsonl"},
        "official_sha256": {"train": None, "test": None},
        "official_bytes": {"train": None, "test": None},
        "hf_rows": {"train": 3012, "test": 753},
        "label_field": "label",
        "label_text_field": "label_text",
        "literature_test": None,
        "literature_note": "CR'nin resmi train/test bolmesi YOK (SentEval 10-kat CV kullanir). "
                           "SetFit/SentEval-CR kartina gore test = orijinal verinin rastgele %20'si "
                           "(HF datasets-server: 753).",
        "license": "HF karti (SetFit/SentEval-CR): lisans alani yok. Kaynak: Customer Reviews "
                   "(Hu & Liu 2004, KDD). Acik lisans yok; akademik arastirma + atif.",
        "citation": "Hu & Liu 2004, Mining and Summarizing Customer Reviews, KDD.",
    },
    "trec": {
        "repo": "SetFit/TREC-QC",
        "revision": "0a34640b3cac3affef6f0abdfb81e3d0ecffcf92",
        "files": {"train": "train.jsonl", "test": "test.jsonl"},
        "official_sha256": {
            "train": "2ccf359da160a8e461c4d85cc4b20aafe5defc3175489fc4f93e9ede20f0f215",
            "test": "fafc3f4576ccfb08a8d8e95a3a93041ebf61deaa8a020e26963617f171bdc6e6",
        },
        "official_bytes": {"train": 1272405, "test": 109385},
        "hf_rows": {"train": 5452, "test": 500},
        # 6 kaba sinif: label_coarse (SetFit makalesi 50 ince sinif 'label' kullanmisti)
        "label_field": "label_coarse",
        "label_text_field": "label_coarse_text",
        "label_code_field": "label_coarse_original",
        "literature_test": 500,
        "literature_note": "Li & Roth 2002: train 5452 (train_5500.label), test 500 (TREC_10).",
        "license": "HF kartlari (SetFit/TREC-QC lisans alani yok; CogComp/trec: 'unknown'). Kaynak: "
                   "Li & Roth 2002 (COLING), UIUC CogComp. Acik lisans yok; akademik + atif.",
        "citation": "Li & Roth 2002, Learning Question Classifiers, COLING.",
    },
    "agnews": {
        "repo": "SetFit/ag_news",
        "revision": "ca5ba619eb034211db5f70932b6702efd21e7c73",
        "files": {"train": "train.jsonl", "test": "test.jsonl"},
        "official_sha256": {
            "train": "ea432c816ef5219d8bd1e049d63f5e05ad76b35e5efd15420d48a96f15ddaa94",
            "test": "68290dee715edcb5a28ff1f3fc933ea7649fb0f01263af94411cfec255c55284",
        },
        "official_bytes": {"train": 33838305, "test": 2133843},
        "hf_rows": {"train": 120000, "test": 7600},
        "label_field": "label",
        "label_text_field": "label_text",
        "label_names_fallback": {0: "World", 1: "Sports", 2: "Business", 3: "Sci/Tech"},
        "literature_test": 7600,
        "literature_note": "Zhang vd. 2015: train 120000, test 7600 (sinif basina 30000/1900).",
        "license": "HF karti (fancyzhx/ag_news): lisans 'unknown'; kart 'akademik topluluk tarafindan "
                   "arastirma ... ve ticari olmayan her turlu etkinlik' icin saglandigini belirtir -> "
                   "TICARI KULLANIM KISITLI kabul edilir. Atif: Zhang vd. 2015.",
        "citation": "Zhang, Zhao & LeCun 2015, Character-level Convolutional Networks for Text "
                    "Classification, NeurIPS.",
    },
}


# --- Yardimcilar ---------------------------------------------------------------------------
def norm(t: str) -> str:
    """Sizinti karsilastirmasi icin normalize metin (protokol: lower + strip)."""
    return t.lower().strip()


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_jsonl(p: Path) -> list[dict]:
    out = []
    with open(p, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                out.append(json.loads(line))
    return out


def jsonl_bytes(rows: list[dict]) -> bytes:
    return "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows).encode("utf-8")


def class_dist(rows: list[dict], n_classes: int) -> dict:
    c = Counter(r["label"] for r in rows if r["label"] >= 0)
    counts = {str(k): c.get(k, 0) for k in range(n_classes)}
    nz = [v for v in counts.values() if v > 0]
    ratio = round(max(nz) / min(nz), 3) if nz else None
    return {"counts": counts, "imbalance_max_min": ratio}


def stratified_val(rows: list[dict], n_val: int, labels: list[int], seed: int) -> set[int]:
    """Sinif-tabakali secim; kotalar en buyuk kalan yontemiyle. Donus: secilen indeksler."""
    N = len(rows)
    by_c = {c: [i for i, r in enumerate(rows) if r["label"] == c] for c in labels}
    exact = {c: n_val * len(by_c[c]) / N for c in labels}
    quota = {c: int(exact[c]) for c in labels}
    rem = n_val - sum(quota.values())
    order = sorted(labels, key=lambda c: (-(exact[c] - quota[c]), c))
    for c in order[:rem]:
        quota[c] += 1
    rng = random.Random(seed)
    chosen: set[int] = set()
    for c in labels:  # sabit sira
        idx = list(by_c[c])
        rng.shuffle(idx)
        chosen.update(idx[: quota[c]])
    return chosen


def sample_fewshot(pool: list[dict], labels: list[int], k: int, seed: int) -> list[int]:
    """SetFit sample_dataset mantigi: seed'li karistir -> her siniftan ilk k -> seed'li karistir.
    (Ayni mantik; setfit/pandas'in RNG'si kullanilmadigi icin setfit ile ayni ornekler DEGIL.)"""
    rng = random.Random(seed)
    idx = list(range(len(pool)))
    rng.shuffle(idx)
    picked = []
    for c in labels:
        picked.extend([i for i in idx if pool[i]["label"] == c][:k])
    rng.shuffle(picked)
    return picked


def overlap(a: list[dict], b: list[dict]) -> int:
    """a'daki ornekler icinde normalize metni b'de de bulunan ornek sayisi."""
    sb = {norm(r["text"]) for r in b}
    return sum(1 for r in a if norm(r["text"]) in sb)


def overlap_unique(a: list[dict], b: list[dict]) -> int:
    return len({norm(r["text"]) for r in a} & {norm(r["text"]) for r in b})


# --- Indirme -------------------------------------------------------------------------------
def download(name: str, cfg: dict) -> dict:
    from huggingface_hub import hf_hub_download

    out = {}
    for split, fname in cfg["files"].items():
        p = Path(hf_hub_download(repo_id=cfg["repo"], filename=fname, repo_type="dataset",
                                 revision=cfg["revision"]))
        digest = sha256_file(p)
        official = cfg["official_sha256"].get(split)
        if official is not None and digest != official:
            sys.exit(f"[HATA] {name}/{split}: sha256 resmi LFS oid ile uyusmuyor "
                     f"({digest} != {official})")
        out[split] = {"path": p, "sha256": digest, "bytes": p.stat().st_size,
                      "official_sha256": official,
                      "sha256_match": (digest == official) if official else None}
    return out


def head_revision(repo: str) -> str | None:
    try:
        from huggingface_hub import HfApi
        return HfApi().dataset_info(repo).sha
    except Exception as e:  # cevrimdisi vb.
        return f"alinamadi: {type(e).__name__}"


# --- Bir seti hazirla (yazmadan; dosya icerikleri bellekte) ----------------------------------
def build(name: str, cfg: dict, raw: dict) -> tuple[dict, dict]:
    lf, ltf = cfg["label_field"], cfg["label_text_field"]
    codef = cfg.get("label_code_field")

    fallback = cfg.get("label_names_fallback", {})

    def conv(r):
        lab = int(r[lf])
        if ltf in r and r[ltf] is not None:
            lt = str(r[ltf])
        elif lab in fallback:
            lt = fallback[lab]
        else:
            sys.exit(f"[HATA] {name}: '{ltf}' alani yok ve etiket {lab} icin yedek ad yok")
        return {"text": r["text"], "label": lab, "label_text": lt}

    recs = {s: [conv(r) for r in read_jsonl(raw[s]["path"])] for s in raw}
    raw_rows = {s: len(v) for s, v in recs.items()}

    # etiket haritasi (tutarlilik + 0..C-1 sureklilik denetimi)
    lmap, cmap = {}, {}
    for s in recs:
        for r_raw, r in zip(read_jsonl(raw[s]["path"]), recs[s]):
            prev = lmap.setdefault(r["label"], r["label_text"])
            if prev != r["label_text"]:
                sys.exit(f"[HATA] {name}: etiket {r['label']} icin farkli adlar: {prev} / {r['label_text']}")
            if codef:
                cmap.setdefault(r["label"], str(r_raw[codef]))
    labels = sorted(lmap)
    if labels != list(range(len(labels))):
        sys.exit(f"[HATA] {name}: etiketler 0..C-1 surekli degil: {labels}")
    C = len(labels)
    labels_json = {str(k): lmap[k] for k in labels}

    test = recs["test"]
    train_raw = recs["train"]
    dev = recs.get("dev")  # yalniz SST-2; HICBIR yerde kullanilmaz

    # bos metin denetimi
    empty_train = sum(1 for r in train_raw if not norm(r["text"]))
    empty_test = sum(1 for r in test if not norm(r["text"]))
    train_raw = [r for r in train_raw if norm(r["text"])]

    # test-ici tekrar (yalniz rapor; test degistirilmez)
    tn = Counter(norm(r["text"]) for r in test)
    test_intra_dup = sum(v - 1 for v in tn.values() if v > 1)
    test_norms = set(tn)

    # (a) train ∩ test -> train tarafindan cikar
    train_test_overlap = sum(1 for r in train_raw if norm(r["text"]) in test_norms)
    train_test_overlap_uniq = len({norm(r["text"]) for r in train_raw} & test_norms)
    t1 = [r for r in train_raw if norm(r["text"]) not in test_norms]

    # (b) train-ici tekrar: etiket catismali gruplar tamamen cikar, digerlerinde ilk kalir
    groups: dict[str, set] = {}
    for r in t1:
        groups.setdefault(norm(r["text"]), set()).add(r["label"])
    conflict = {k for k, v in groups.items() if len(v) > 1}
    conflict_rows = sum(1 for r in t1 if norm(r["text"]) in conflict)
    seen, clean, dup_rows = set(), [], 0
    for r in t1:
        k = norm(r["text"])
        if k in conflict:
            continue
        if k in seen:
            dup_rows += 1
            continue
        seen.add(k)
        clean.append(r)

    # (c) validation
    N = len(clean)
    n_val = min(VAL_MAX, max(VAL_MIN, round(VAL_FRAC * N)))
    val_idx = stratified_val(clean, n_val, labels, VAL_SEED)
    val = [r for i, r in enumerate(clean) if i in val_idx]
    pool = [r for i, r in enumerate(clean) if i not in val_idx]

    # (d) 8-shot orneklemleri
    fewshot, fs_union = {}, set()
    for s in FEWSHOT_SEEDS:
        idx = sample_fewshot(pool, labels, K_SHOT, s)
        fewshot[s] = [pool[i] for i in idx]
        fs_union.update(idx)

    # (e) etiketsiz 2000 (train_pool - 8-shot birlesimi)
    cand = [i for i in range(len(pool)) if i not in fs_union]
    rng = random.Random(UNL_SEED)
    unl_idx = rng.sample(cand, min(N_UNL, len(cand)))
    unl_gold = [pool[i] for i in unl_idx]
    unl = [{"text": r["text"], "label": -1, "label_text": None} for r in unl_gold]

    files = {
        "labels.json": (json.dumps(labels_json, ensure_ascii=False, indent=2) + "\n").encode("utf-8"),
        "test.jsonl": jsonl_bytes(test),
        "val.jsonl": jsonl_bytes(val),
        "train_pool.jsonl": jsonl_bytes(pool),
        "unlabeled_2000.jsonl": jsonl_bytes(unl),
        "unlabeled_2000_gold.jsonl": jsonl_bytes(unl_gold),
    }
    for s in FEWSHOT_SEEDS:
        files[f"fewshot_{K_SHOT}_seed{s}.jsonl"] = jsonl_bytes(fewshot[s])

    split_rows = {"test": test, "val": val, "train_pool": pool, "unlabeled_2000_gold": unl_gold}
    split_rows.update({f"fewshot_{K_SHOT}_seed{s}": fewshot[s] for s in FEWSHOT_SEEDS})

    fs_all = [pool[i] for i in sorted(fs_union)]
    leak = {
        "normalizasyon": "text.lower().strip()",
        "ham_train_bos_metin_cikarilan": empty_train,
        "test_bos_metin": empty_test,
        "test_ici_tekrar_ornek": test_intra_dup,
        "ham_train_kesisim_test_ornek_cikarilan": train_test_overlap,
        "ham_train_kesisim_test_benzersiz_metin": train_test_overlap_uniq,
        "train_ici_tekrar_cikarilan": dup_rows,
        "train_ici_etiket_catismali_cikarilan_ornek": conflict_rows,
        "train_ici_etiket_catismali_grup": len(conflict),
        "son_durum": {
            "train_pool∩test": overlap(pool, test),
            "val∩test": overlap(val, test),
            "train_pool∩val": overlap(pool, val),
            "fewshot_birlesim∩test": overlap(fs_all, test),
            "fewshot_birlesim∩val": overlap(fs_all, val),
            "unlabeled∩test": overlap(unl_gold, test),
            "unlabeled∩val": overlap(unl_gold, val),
            "unlabeled∩fewshot_birlesim": overlap(unl_gold, fs_all),
            "fewshot_birlesim⊂train_pool (beklenen=birlesim boyutu)": overlap(fs_all, pool),
        },
    }
    if dev is not None:
        leak["sst2_resmi_dev_KULLANILMADI"] = {
            "dev_satir": len(dev),
            "dev∩test": overlap(dev, test),
            "dev∩train_pool": overlap(dev, pool),
            "dev∩val": overlap(dev, val),
            "dev_sinif_dagilimi": class_dist(dev, C),
        }
    must_zero = ["train_pool∩test", "val∩test", "train_pool∩val", "fewshot_birlesim∩test",
                 "fewshot_birlesim∩val", "unlabeled∩test", "unlabeled∩val",
                 "unlabeled∩fewshot_birlesim"]
    for k in must_zero:
        if leak["son_durum"][k] != 0:
            sys.exit(f"[HATA] {name}: sizinti denetimi basarisiz: {k} = {leak['son_durum'][k]}")

    info = {
        "hf_repo": cfg["repo"],
        "hf_revision": cfg["revision"],
        "label_field_kaynak": lf,
        "label_text_field_kaynak": ltf,
        "labels": labels_json,
        "label_kodlari": {str(k): cmap[k] for k in labels} if codef else None,
        "n_classes": C,
        "ham_dosyalar": {s: {"dosya": cfg["files"][s], "satir": raw_rows[s],
                             "bayt": raw[s]["bytes"], "sha256": raw[s]["sha256"],
                             "resmi_sha256": raw[s]["official_sha256"],
                             "resmi_bayt": cfg["official_bytes"].get(s),
                             "sha256_eslesme": raw[s]["sha256_match"],
                             "hf_datasets_server_satir": cfg["hf_rows"].get(s)}
                         for s in raw},
        "temiz_train_satir": N,
        "val_n": n_val,
        "val_kural": f"min({VAL_MAX}, max({VAL_MIN}, round({VAL_FRAC}*N_temiz_train))), tabakali, seed={VAL_SEED}",
        "fewshot_birlesim_benzersiz": len(fs_union),
        "dagilim": {k: class_dist(v, C) for k, v in split_rows.items()},
        "sizinti": leak,
        "literatur_test": cfg["literature_test"],
        "literatur_not": cfg["literature_note"],
        "lisans": cfg["license"],
        "atif": cfg["citation"],
        "dosyalar": {fn: {"satir": b.count(b"\n") if fn.endswith(".jsonl") else None,
                          "bayt": len(b), "sha256": hashlib.sha256(b).hexdigest()}
                     for fn, b in files.items()},
    }
    return files, info


# --- Manifest (md) -------------------------------------------------------------------------
def render_md(m: dict) -> str:
    L = []
    a = L.append
    a("# Veri Manifesti — SST-2, CR, TREC (6 kaba sınıf), AG News (Konu 1.9 / nlp-9)")
    a("")
    a("> Bu dosya `scripts/veri_hazirla.py` tarafından OTOMATİK üretilir; elle düzenlemeyin. "
      "Tüm sayılar betiğin çalıştırılmasından ölçülmüştür.")
    a("")
    a(f"İndirme/hazırlama komutu: `{m['komut']}`  ")
    a(f"Yeniden-üretim kontrolü: `{m['kontrol_komutu']}`  ")
    a(f"Tarih (UTC): {m['tarih_utc']} · Hedef makine: {m['makine']} · Ortam: Python {m['python']} "
      f"(`{m['python_exe']}`), huggingface_hub {m['huggingface_hub']} · HF_HOME=`{m['hf_home']}`  ")
    a(f"Betik sha256: `{m['betik_sha256']}`")
    a("")
    a("## Kaynak seçimi ve gerekçe")
    a("- SetFit makalesinin (Tunstall vd. 2022) kullandığı SetFit hub sürümleri seçildi: aynı metin "
      "ön-işlemesi (tokenize edilmiş SentEval biçimi) ve aynı resmî test kümeleri → SetFit literatürüyle "
      "doğrudan karşılaştırılabilirlik. Hepsi düz JSONL; `hf_hub_download` ile **sabit commit**'te "
      "indirilir (script tabanlı yükleyici yok, `datasets` sürümünden bağımsız).")
    a("- SST-2: `SetFit/sst2` (cümle düzeyi, etiketli test=1821). GLUE `stanfordnlp/sst2` test etiketsiz "
      "olduğundan seçilmedi. Resmî dev (872) **hiçbir yerde kullanılmaz** (yalnız sızıntı raporu); "
      "seçim kümesi train'den ayrılır (alan-protokolleri §01, sözleşme V4).")
    a("- CR: `SetFit/SentEval-CR` (resmî bölme yok; kart: test = rastgele %20).")
    a("- TREC: `SetFit/TREC-QC`, etiket = `label_coarse` (6 kaba sınıf), ad = `label_coarse_text`. "
      "`trec` (CogComp) yerine seçildi: aynı Li & Roth train/test, düz JSONL, sabitlenebilir commit.")
    a("- AG News: `SetFit/ag_news` (= `ag_news` + `label_text` alanı; aynı 120000/7600).")
    a("")
    a("## Protokol parametreleri")
    a(f"- Validation: train'den (test/tekrar temizliği SONRASI) sınıf-tabakalı, **seed={VAL_SEED}**, "
      f"n = min({VAL_MAX}, max({VAL_MIN}, round({VAL_FRAC}·N))). Gerekçe: büyük setlerde 500 (seçim "
      f"gürültüsü ~±2 puan, CPU bütçesine uygun), küçük setlerde (CR) ≈%10 ama ≥{VAL_MIN}; few-shot "
      f"havuzu bundan etkilenmez (sınıf başına 8 örnek yeter).")
    a(f"- 8-shot örneklemleri: seed {FEWSHOT_SEEDS}, sınıf başına {K_SHOT}, train_pool'dan, SetFit "
      "`sample_dataset` mantığı (seed'li karıştır → her sınıftan ilk 8 → seed'li karıştır). Aynı "
      "dosyalar TÜM koşumlarda kullanılır. Not: setfit/pandas RNG'si kullanılmadığından setfit'in "
      "kendi örnekleriyle birebir aynı değildir (mantık aynı).")
    a(f"- unlabeled_2000: train_pool − (5 few-shot örneklemin birleşimi) içinden seed={UNL_SEED}, "
      f"{N_UNL} örnek; `label=-1`. Gerçek etiketler `unlabeled_2000_gold.jsonl`'da (yalnız "
      "pseudo-label doğruluğu ölçümü için; eğitimde KULLANILMAZ).")
    a("- TEST KİLİTLİ: `data/<set>/test.jsonl` yalnız yazıldı ve istatistiği alındı; döngü boyunca kullanılmaz.")
    a("")
    for name, s in m["setler"].items():
        a(f"## {name} — `{s['hf_repo']}` @ `{s['hf_revision']}`")
        hr = m["hf_head"].get(name)
        a(f"Hub HEAD (indirme anı): `{hr}` " + ("(sabit commit ile aynı)" if hr == s['hf_revision']
                                                else "(FARKLI veya alınamadı — sabit commit kullanıldı)"))
        a("")
        a("### Bütünlük (ham dosyalar)")
        a("| bölüm | dosya | satır | HF datasets-server satır | bayt (ölçülen / resmî) | sha256 ölçülen | resmî LFS sha256 eşleşme |")
        a("|---|---|---|---|---|---|---|")
        for sp, d in s["ham_dosyalar"].items():
            match = {True: "EVET", False: "HAYIR", None: "resmî hash yok (LFS değil)"}[d["sha256_eslesme"]]
            a(f"| {sp} | {d['dosya']} | {d['satir']} | {d['hf_datasets_server_satir']} | "
              f"{d['bayt']} / {d['resmi_bayt']} | `{d['sha256']}` | {match} |")
        a("")
        a("### Split ve üretilen dosyalar")
        a("| dosya | satır | sha256 | kaynak |")
        a("|---|---|---|---|")
        src = {"test.jsonl": "resmî test (kilitli)",
               "val.jsonl": f"temiz train'den tabakalı seed={VAL_SEED}",
               "train_pool.jsonl": "temiz train − val",
               "unlabeled_2000.jsonl": f"train_pool − fewshot birleşimi, seed={UNL_SEED}, label=-1",
               "unlabeled_2000_gold.jsonl": "unlabeled_2000'in gerçek etiketleri (yalnız analiz)",
               "labels.json": "int → ad"}
        for fn, d in s["dosyalar"].items():
            a(f"| {fn} | {d['satir'] if d['satir'] is not None else '—'} | `{d['sha256']}` | "
              f"{src.get(fn, 'train_pool, SetFit sample_dataset mantığı')} |")
        a("")
        a(f"Temiz train = {s['temiz_train_satir']} · val = {s['val_n']} ({s['val_kural']}) · "
          f"few-shot birleşimi (5 seed, benzersiz) = {s['fewshot_birlesim_benzersiz']}")
        a("")
        a("### Sınıf dağılımı")
        labs = s["labels"]
        hdr = " | ".join(f"{k}: {v}" + (f" ({s['label_kodlari'][k]})" if s.get("label_kodlari") else "")
                         for k, v in labs.items())
        a(f"Etiketler: {hdr}")
        a("")
        a("| bölüm | " + " | ".join(labs.keys()) + " | maks/min |")
        a("|---|" + "---|" * len(labs) + "---|")
        for sp, d in s["dagilim"].items():
            a(f"| {sp} | " + " | ".join(str(d["counts"][k]) for k in labs) +
              f" | {d['imbalance_max_min']} |")
        a("")
        a("### Sızıntı denetimi (normalize metin: lower+strip)")
        lk = s["sizinti"]
        a(f"- Ham train ∩ test: **{lk['ham_train_kesisim_test_ornek_cikarilan']}** örnek "
          f"({lk['ham_train_kesisim_test_benzersiz_metin']} benzersiz metin) → train tarafından çıkarıldı.")
        a(f"- Train-içi tekrar çıkarılan: {lk['train_ici_tekrar_cikarilan']} · etiket çatışmalı "
          f"grup: {lk['train_ici_etiket_catismali_grup']} ({lk['train_ici_etiket_catismali_cikarilan_ornek']} "
          f"örnek, tamamen çıkarıldı) · boş metin: {lk['ham_train_bos_metin_cikarilan']}")
        a(f"- Test-içi tekrar (değiştirilmedi, yalnız rapor): {lk['test_ici_tekrar_ornek']}")
        a("- Son durum (çakışan örnek sayısı): " +
          " · ".join(f"{k}: {v}" for k, v in lk["son_durum"].items()))
        if "sst2_resmi_dev_KULLANILMADI" in lk:
            d = lk["sst2_resmi_dev_KULLANILMADI"]
            a(f"- SST-2 resmî dev ({d['dev_satir']} satır, KULLANILMADI): dev∩test {d['dev∩test']} · "
              f"dev∩train_pool {d['dev∩train_pool']} · dev∩val {d['dev∩val']}")
        a("")
        a("### Lisans ve etik")
        a(f"- {s['lisans']}")
        a(f"- Atıf: {s['atif']}")
        a("")
        a("### Literatürle uyum")
        lt = s["literatur_test"]
        got = s["ham_dosyalar"]["test"]["satir"]
        if lt is None:
            a(f"- Resmî literatür test boyutu yok. Ölçülen test = {got}. {s['literatur_not']}")
        else:
            a(f"- Literatür test = {lt} · ölçülen = {got} → " + ("UYUMLU" if lt == got else "**UYUMSUZ**")
              + f". {s['literatur_not']}")
        a("")
    a("## Belirsizlikler")
    for b in m["belirsizlikler"]:
        a(f"- {b}")
    a("")
    return "\n".join(L)


BELIRSIZLIKLER = [
    "Lisanslar: dört setin HF kartında da açık lisans yok ('unknown' / alan yok). Akademik bildiri "
    "kullanımı yaygın ve atıfla yapılır; AG News kartı ticari olmayan kullanım ifade eder. Ticari "
    "kullanım iddiası yapılmaz.",
    "SetFit makalesinde SST-2 ve TREC-QC 'geliştirme' setleridir (SetFit hiperparametreleri bunlarda "
    "seçilmiş) → bu iki sette SetFit lehine hafif iyimserlik olası; makalede belirtilmeli. SetFit "
    "makalesi TREC'i 50 ince sınıfla kullanır; biz 6 kaba sınıf kullanıyoruz (sayılar doğrudan "
    "karşılaştırılamaz).",
    "SetFit makalesi 10 rastgele eğitim bölmesi kullanır; bu çalışma 5 (seed 0–4, konu kartı kısıtı).",
    "CR'nin resmî test bölmesi yoktur; SetFit/SentEval-CR'nin rastgele %20 testi kullanıldı (başka "
    "çalışmaların CR sayıları farklı bölmelere/10-kat CV'ye dayanabilir).",
    "Sızıntı denetimi yalnız tam normalize metin eşleşmesidir (lower+strip); yakın-kopya (paraphrase, "
    "noktalama farkı) tespit edilmez.",
    "Sıfır-atış LLM (Qwen2.5-1.5B) ön-eğitim verisinde bu kamuya açık test kümelerini görmüş olabilir "
    "(veri kontaminasyonu); doğrulanamaz, makalede sınırlılık olarak yazılmalı.",
]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--kontrol", action="store_true",
                    help="Dosya yazmadan yeniden üret ve data_manifest.json'daki hash'lerle karşılaştır.")
    args = ap.parse_args()
    # -I modunda PYTHONIOENCODING yok sayilir; Windows konsolunda Turkce/∩ karakterleri icin:
    for _s in (sys.stdout, sys.stderr):
        try:
            _s.reconfigure(encoding="utf-8")
        except Exception:
            pass

    import huggingface_hub

    all_files, infos, heads = {}, {}, {}
    for name, cfg in DATASETS.items():
        print(f"[{name}] indiriliyor: {cfg['repo']}@{cfg['revision'][:10]}", flush=True)
        raw = download(name, cfg)
        heads[name] = head_revision(cfg["repo"])
        files, info = build(name, cfg, raw)
        all_files[name], infos[name] = files, info
        print(f"[{name}] test={info['dosyalar']['test.jsonl']['satir']} val={info['val_n']} "
              f"train_pool={info['dosyalar']['train_pool.jsonl']['satir']} "
              f"train∩test_cikarilan={info['sizinti']['ham_train_kesisim_test_ornek_cikarilan']}", flush=True)

    mpath = DATA / "data_manifest.json"
    if args.kontrol:
        old = json.loads(mpath.read_text(encoding="utf-8"))
        bad = 0
        for name, info in infos.items():
            for fn, d in info["dosyalar"].items():
                o = old["setler"][name]["dosyalar"].get(fn, {}).get("sha256")
                disk = DATA / name / fn
                dh = sha256_file(disk) if disk.exists() else None
                ok = (o == d["sha256"] == dh)
                bad += (not ok)
                print(f"{'OK ' if ok else 'FARK'} {name}/{fn} yeni={d['sha256'][:12]} "
                      f"manifest={str(o)[:12]} disk={str(dh)[:12]}")
        print("KONTROL:", "TÜM HASH'LER AYNI" if bad == 0 else f"{bad} FARK")
        sys.exit(1 if bad else 0)

    for name, files in all_files.items():
        d = DATA / name
        d.mkdir(parents=True, exist_ok=True)
        for fn, b in files.items():
            with open(d / fn, "wb") as f:
                f.write(b)

    py = Path(sys.executable)
    manifest = {
        "komut": '$env:HF_HOME="$env:LOCALAPPDATA\\dz\\1-9\\hf_cache"; $env:PYTHONIOENCODING="utf-8"; '
                 '& "$env:LOCALAPPDATA\\dz\\1-9\\.venv\\Scripts\\python.exe" -I scripts\\veri_hazirla.py',
        "kontrol_komutu": '& "$env:LOCALAPPDATA\\dz\\1-9\\.venv\\Scripts\\python.exe" -I scripts\\veri_hazirla.py --kontrol',
        "tarih_utc": _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%S"),
        "makine": f"{platform.node()} ({platform.system()} {platform.release()}, {platform.machine()})",
        "python": platform.python_version(),
        "python_exe": str(py),
        "huggingface_hub": huggingface_hub.__version__,
        "hf_home": os.environ.get("HF_HOME"),
        "betik_sha256": sha256_file(Path(__file__)),
        "parametreler": {"val_seed": VAL_SEED, "unl_seed": UNL_SEED, "fewshot_seeds": FEWSHOT_SEEDS,
                         "k_shot": K_SHOT, "val_max": VAL_MAX, "val_min": VAL_MIN,
                         "val_frac": VAL_FRAC, "n_unlabeled": N_UNL,
                         "normalizasyon": "lower+strip"},
        "hf_head": heads,
        "setler": infos,
        "belirsizlikler": BELIRSIZLIKLER,
    }
    mpath.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8",
                     newline="\n")
    (DATA / "data_manifest.md").write_text(render_md(manifest), encoding="utf-8", newline="\n")
    print(f"Yazıldı: {mpath} ve data_manifest.md")


if __name__ == "__main__":
    main()
