# -*- coding: utf-8 -*-
"""ortak_onbellek.py — ALT-1 / H01 / H02 / H03 varyantlarının paylaştığı yardımcılar.
scripts/ortak.py'yi İÇE AKTARIR (değiştirmez). Burada yalnız: önbellek dosya adları, tabakalı indeks
(ortak.degerlendirme_verisi ile birebir aynı algoritma, indeks döndüren hâli), U bölüntüsü, dosya-erişim
günlüğü (audit hook) ve küçük sayısal yardımcılar."""
import hashlib
import json
import random
import sys
from pathlib import Path

VAR = Path(__file__).resolve().parents[1]          # WS/varyantlar
WS = VAR.parent
sys.path.insert(0, str(WS / "scripts"))
import ortak  # noqa: E402

ONBELLEK_KALICI = WS / "onbellek" / "llm0"          # ALT-1 tam önbellek (aşama 3)
EBEVEYN_LLM0 = "20261018-052349_baseline_llm0_s0"     # baseline_llm0 aşama-3
EBEVEYN_SF = {0: "20261018-031643_baseline_setfit_s0", 1: "20261018-034512_baseline_setfit_s1",
              2: "20261018-040929_baseline_setfit_s2", 3: "20261018-043535_baseline_setfit_s3",
              4: "20261018-045821_baseline_setfit_s4"}   # baseline_setfit aşama-3 (k3-baseline-v2)
U_N = 2000
U_BOLUNTU_SEED = 1234      # H01 kartı: numpy RandomState(1234).permutation(2000) → 5 × 400
U_BLOK = 400
ICERIK_SERBEST = ["N/A", "", "[MASK]"]                 # Zhao 2021 içerik-serbest girdiler (H01 kartı (d), A2)
NEG_KONTROL = {"agnews": "sst2"}                        # H01 kartı (e): AG önseli SST-2 U'sundan (alan-dışı)


def tabakali_indeks(rows, limit):
    """ortak.degerlendirme_verisi ile AYNI algoritma; satır indekslerini döndürür (limit 0 → hepsi, dosya sırası)."""
    if not (limit and 0 < limit < len(rows)):
        return list(range(len(rows)))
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
    return secilen


def u_permutasyon():
    import numpy as np
    return np.random.RandomState(U_BOLUNTU_SEED).permutation(U_N)


def u_alt_kume(k):
    """H01 'seed' k = U'nun sabit 5'li ayrık bölüntüsündeki k. blok (400 indeks)."""
    p = u_permutasyon()
    return [int(i) for i in p[k * U_BLOK:(k + 1) * U_BLOK]]


def u_limitli_indeks(limit):
    """Limitli (duman/ön-uçuş) U alt kümesi: her bölüntü bloğunun ilk limit//5 elemanı (5 alt kümenin hepsi temsil
    edilir; dosya sırasına güvenilmez). limit 0 → 2000'in tamamı (dosya sırası)."""
    if not limit or limit >= U_N:
        return list(range(U_N))
    p = u_permutasyon()
    n = max(1, limit // 5)
    return [int(i) for k in range(5) for i in p[k * U_BLOK:k * U_BLOK + n]]


def norm(t):
    return t.lower().strip()       # data_manifest normalizasyonu


def sha256_metin_listesi(texts):
    h = hashlib.sha256()
    for t in texts:
        h.update(t.encode("utf-8")); h.update(b"\n")
    return h.hexdigest()


def sha256_dosya(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def onbellek_yol(d, st, ad):
    """ad: val | u2000 | icerikserbest | negkontrol_<yabanci>"""
    return Path(d) / f"logp_{st}_{ad}.npy", Path(d) / f"idx_{st}_{ad}.npy"


def manifest_yol(d, st):
    return Path(d) / f"onbellek_{st}.json"


def onbellek_oku(d, st, ad):
    import numpy as np
    lp, ix = onbellek_yol(d, st, ad)
    return np.load(lp), np.load(ix)


def manifest_oku(d, st):
    p = manifest_yol(d, st)
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def softmax_satir(S):
    import numpy as np
    Z = np.exp(S - S.max(1, keepdims=True))
    return Z / Z.sum(1, keepdims=True)


def ece10(prob, gold):
    import numpy as np
    conf = prob.max(1); pred = prob.argmax(1); dogru = (pred == np.asarray(gold)).astype(float)
    e, n = 0.0, len(gold)
    for b in range(10):
        lo, hi = b / 10, (b + 1) / 10
        m = (conf > lo) & (conf <= hi) if b else (conf >= lo) & (conf <= hi)
        if m.any():
            e += m.sum() / n * abs(dogru[m].mean() - conf[m].mean())
    return float(e)


def tv_mesafe(pred, gold, K):
    n = max(1, len(gold))
    return 0.5 * sum(abs(sum(1 for p in pred if p == c) / n - sum(1 for g in gold if g == c) / n) for c in range(K))


class DosyaErisimGunlugu:
    """sys.addaudithook('open') ile çalışma-anı dosya erişim günlüğü (H01 kartı denetim (a)).
    Yalnız WS altındaki data/ dosyaları kaydedilir."""
    def __init__(self):
        self.acilan = []
        kok = str(ortak.DATA).lower()

        def kanca(olay, args):
            if olay == "open" and args and isinstance(args[0], (str, bytes, Path)):
                try:
                    s = str(args[0] if not isinstance(args[0], bytes) else args[0].decode("utf-8", "replace"))
                except Exception:
                    return
                if s.lower().startswith(kok) or "\\data\\" in s.lower() or "/data/" in s.lower():
                    if s not in self.acilan:
                        self.acilan.append(s)
        sys.addaudithook(kanca)

    def gold_sayisi(self):
        return sum(1 for s in self.acilan if "_gold" in Path(s).name)

    def test_sayisi(self):
        return sum(1 for s in self.acilan if Path(s).name == "test.jsonl")


def data_manifest():
    return json.loads((ortak.DATA / "data_manifest.json").read_text(encoding="utf-8"))
