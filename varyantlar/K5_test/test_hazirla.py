# -*- coding: utf-8 -*-
"""test_hazirla.py — K5 kuyruğu hazırlanırken BİR KEZ koşulur (test kilidi açılmadan): etiketsiz test metin dosyaları
ve AG alt1000 indeks dosyası üretir, sha256'larını dondurur.

  data/<set>/test_metin.jsonl     {"test_index": i, "text": ...} — test.jsonl'ın YALNIZ 'text' alanı (label/label_text
                                  alanları okunup ATILIR; hiçbir etiket değeri yazdırılmaz, sayılmaz, saklanmaz)
  data/agnews/test_alt1000_idx.json  tabakasız: sorted(random.Random(1234).sample(range(7600), 1000)) — yalnız
                                  indeks sayısına bağlı, etiket gerektirmez (AG testi 1900×4 dengeli: data_manifest)
  varyantlar/K5_test/test_metin_manifest.json  sha256'lar (test.jsonl kaynak, test_metin, alt1000)

Var olan manifest varsa ÜZERİNE YAZMAZ; --kontrol ile yeniden üretip sha256 eşitliğini doğrular.
"""
import argparse
import hashlib
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "scripts"))
import ortak  # noqa: E402

SEED = 1234
N_ALT = 1000


def sha(b: bytes):
    return hashlib.sha256(b).hexdigest()


def uret():
    out, ms, n = {}, {}, {}
    for st in ortak.SETLER:
        src = ortak.DATA / st / "test.jsonl"
        ms[st] = sha(src.read_bytes())
        satir = []
        with open(src, encoding="utf-8") as f:
            for s in f:
                if s.strip():
                    satir.append(json.loads(s)["text"])       # yalnız metin; etiket alanlarına erişilmez
        n[st] = len(satir)
        out[st] = "".join(json.dumps({"test_index": i, "text": t}, ensure_ascii=False) + "\n"
                          for i, t in enumerate(satir)).encode("utf-8")
    idx = sorted(random.Random(SEED).sample(range(n["agnews"]), N_ALT))
    alt = json.dumps({"aciklama": f"AG News test tabakasız alt küme: sorted(random.Random({SEED}).sample(range({n['agnews']}), "
                                  f"{N_ALT})); etiket okunmadan seçildi (K5 test planı, dondurulmuş)",
                      "seed": SEED, "n": N_ALT, "n_kaynak": n["agnews"], "indeksler": idx},
                     ensure_ascii=False, indent=1).encode("utf-8")
    return out, alt, ms, n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kontrol", action="store_true")
    a = ap.parse_args()
    man_yol = HERE / "test_metin_manifest.json"
    out, alt, ms, n = uret()
    man = {"aciklama": "K5 test etiketsiz metin dosyaları + AG alt1000 (test_hazirla.py; test kilidi açılmadan dondurulmuş)",
           "kaynak_test_sha256": ms, "n_test": n,
           "test_metin_sha256": {st: sha(b) for st, b in out.items()},
           "agnews_alt1000_sha256": sha(alt), "agnews_alt1000_seed": SEED, "agnews_alt1000_n": N_ALT}
    if man_yol.exists():
        eski = json.loads(man_yol.read_text(encoding="utf-8"))
        ayni = all(eski[k] == man[k] for k in ("kaynak_test_sha256", "n_test", "test_metin_sha256", "agnews_alt1000_sha256"))
        print("KONTROL:", "AYNI" if ayni else "FARKLI!")
        return 0 if ayni else 2
    if a.kontrol:
        print("manifest yok"); return 2
    for st, b in out.items():
        (ortak.DATA / st / "test_metin.jsonl").write_bytes(b)
    (ortak.DATA / "agnews" / "test_alt1000_idx.json").write_bytes(alt)
    man_yol.write_text(json.dumps(man, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(man, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
