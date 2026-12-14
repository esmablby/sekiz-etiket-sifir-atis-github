# -*- coding: utf-8 -*-
"""k5_ortak.py — K5 test koşumlarının paylaştığı yardımcılar (rakip koduna ve scripts/'e dokunmaz).

TEST ETİKETİ DİSİPLİNİ (K5, test kilidi BİR KEZ):
  * Tahminler yalnız ETİKETSİZ metin dosyalarından üretilir: data/<set>/test_metin.jsonl ({"test_index", "text"}),
    kuyruk hazırlanırken test_hazirla.py ile test.jsonl'dan yalnız 'text' alanı alınarak yazıldı (sha256 manifestte).
  * data/<set>/test.jsonl (etiketli) YALNIZ test_etiket_oku() ile ve YALNIZ --test-etiket 1 verilmiş koşumda,
    bütün tahminler diske yazıldıktan SONRA açılır. Audit hook (oo.DosyaErisimGunlugu) her 'test.jsonl' açılışını sayar;
    metrics: denetim_etiketli_testjsonl_erisim (aşama 1–2 = 0 beklenir; aşama 3 = 1).
  * AG alt1000 = data/agnews/test_alt1000_idx.json (tabakasız, random.Random(1234).sample(range(7600), 1000), sıralı;
    etiket okunmadan seçildi; sha256 sabit, her okumada doğrulanır).
"""
import hashlib
import json
import os
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VAR = HERE.parent
sys.path.insert(0, str(VAR / "llm_onbellek"))
import ortak_onbellek as oo  # noqa: E402
from ortak_onbellek import ortak  # noqa: E402

WS = ortak.WS
DATA = ortak.DATA
MANIFEST = HERE / "test_metin_manifest.json"
ALT1000 = DATA / "agnews" / "test_alt1000_idx.json"
CKPT_KOK = Path(os.environ.get("LOCALAPPDATA", str(Path.home() / "AppData" / "Local"))) / "dz" / "1-9" / "ckpt"
KIRMIZI = {"sst2": 0.950, "cr": 0.924, "trec": 0.974, "agnews": 0.938}


def sha256_dosya(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def manifest():
    return json.loads(MANIFEST.read_text(encoding="utf-8"))


def test_metin_oku(st):
    """→ (indeksler, metinler) — etiketsiz dosyadan; sha256 manifeste karşı doğrulanır."""
    yol = DATA / st / "test_metin.jsonl"
    M = manifest()
    assert sha256_dosya(yol) == M["test_metin_sha256"][st], f"{st}: test_metin.jsonl değişmiş"
    rows = ortak.jsonl_oku(yol)
    assert all(set(r) == {"test_index", "text"} for r in rows), f"{st}: test_metin.jsonl'da beklenmeyen alan"
    assert [r["test_index"] for r in rows] == list(range(len(rows)))
    return [r["text"] for r in rows]


def alt1000():
    M = manifest()
    assert sha256_dosya(ALT1000) == M["agnews_alt1000_sha256"], "test_alt1000_idx.json değişmiş"
    d = json.loads(ALT1000.read_text(encoding="utf-8"))
    return [int(i) for i in d["indeksler"]]


def test_secimi(st, ag_alt1000=False, limit=0):
    """Değerlendirilecek test indeksleri (ETİKETSİZ seçim). limit>0: sabit seed'li tabakasız örneklem (duman/ön-uçuş)."""
    n = len(test_metin_oku(st))
    idx = alt1000() if (st == "agnews" and ag_alt1000) else list(range(n))
    if limit and 0 < limit < len(idx):
        idx = sorted(random.Random(1234).sample(idx, limit))
    return idx


def test_etiket_oku(st, idx, metinler):
    """ETİKETLİ test dosyasını açar (yalnız --test-etiket 1, tahminler yazıldıktan sonra). Metin hizası doğrulanır."""
    rows = ortak.jsonl_oku(DATA / st / "test.jsonl")
    M = manifest()
    assert len(rows) == M["n_test"][st]
    for j, i in enumerate(idx):
        assert rows[i]["text"] == metinler[j], f"{st}: test metni hizası bozuk (indeks {i})"
    return [int(rows[i]["label"]) for i in idx]


def cogunluk(pred, K):
    n = max(1, len(pred))
    return max(sum(1 for p in pred if p == c) for c in range(K)) / n


def test_metrikleri(m, on, st, gold, pred, prob, K, alt_idx=None, idx=None):
    """m[f'{on}acc_{st}'] vb. on: 'test_' (ham/ana) ya da 'kal_test_'. alt_idx: AG alt1000 (tam testten okunur)."""
    acc, f1m, sinif, ent, cog = ortak.metrikler(gold, pred, K)
    m[f"{on}acc_{st}"] = acc
    m[f"{on}f1macro_{st}"] = f1m
    m[f"{on}cogunluk_orani_{st}"] = cog
    m[f"{on}tahmin_entropi_{st}"] = ent
    m[f"{on}tv_{st}"] = oo.tv_mesafe(pred, gold, K)
    if prob is not None:
        m[f"{on}ece_{st}"] = oo.ece10(prob, gold)
    if alt_idx is not None and idx is not None:
        pos = {v: j for j, v in enumerate(idx)}
        sec = [pos[i] for i in alt_idx if i in pos]
        if len(sec) == len(alt_idx):
            a2, f2, *_ = ortak.metrikler([gold[j] for j in sec], [pred[j] for j in sec], K)
            m[f"{on}acc_{st}_alt1000"] = a2
            m[f"{on}f1macro_{st}_alt1000"] = f2
    return sinif


def ortalamalar(m, on, setler):
    """test_acc_ort / test_f1macro_ort (değerlendirilen kümeler üzerinden) ve *_ort_alt1000 (AG alt1000 ile)."""
    if all(f"{on}acc_{s}" in m for s in setler):
        m[f"{on}acc_ort"] = sum(m[f"{on}acc_{s}"] for s in setler) / len(setler)
        m[f"{on}f1macro_ort"] = sum(m[f"{on}f1macro_{s}"] for s in setler) / len(setler)
    if set(setler) == set(ortak.SETLER):
        def al(s, k):
            return m.get(f"{on}{k}_{s}_alt1000", m.get(f"{on}{k}_{s}")) if s == "agnews" else m.get(f"{on}{k}_{s}")
        a = [al(s, "acc") for s in setler]; f = [al(s, "f1macro") for s in setler]
        if all(x is not None for x in a):
            m[f"{on}acc_ort_alt1000"] = sum(a) / len(a)
            m[f"{on}f1macro_ort_alt1000"] = sum(f) / len(f)


def preds_test_yaz(rd, st, idx, metinler, gold, satirlar):
    """satirlar: her örnek için ek alanlar dict'i (pred, skorlar, ...). gold None → etiketsiz."""
    with open(Path(rd) / f"preds_test_{st}.jsonl", "w", encoding="utf-8") as f:
        for j, i in enumerate(idx):
            d = {"test_index": i, "text": metinler[j], "gold": (None if gold is None else gold[j])}
            d.update(satirlar[j])
            f.write(json.dumps(d, ensure_ascii=False) + "\n")


def sonlu_mu(arr):
    import numpy as np
    return bool(np.isfinite(np.asarray(arr, dtype=float)).all())


def kol_kopya(m, kol):
    """Beklenti kuralları kola özgü olsun diye (ikincil_aralik metriği taşıyan HER koşuma uygulanır) doğruluk ve
    yeniden-üretim anahtarlarının '<kol>_' önekli kopyaları: sf, h03, llm1, h01, p2..p5."""
    for k in list(m):
        if k.startswith(("test_acc_", "kal_test_acc_", "test_ham_acc_", "valrep_uyum_min", "valrep_maxdlogp",
                         "val_acc_ort", "testmetin_cogunluk_orani_", "kal_testmetin_cogunluk_orani_")):
            m[f"{kol}_{k}"] = m[k]


def sans_ustu(acc, st):
    return acc - ortak.SANS[st]
