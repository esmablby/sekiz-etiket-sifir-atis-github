# -*- coding: utf-8 -*-
"""pseudo_sec.py — H02/H03 ortak P_k: sınıf-dengeli LLM0 sahte etiketleri (ham skor; kalibrasyon YOK).

Kural (H02 kartı "Değişen tek şey", ön-kayıtlı, val'de ayarlanmaz):
  her c sınıfı için: aday = ham LLM0 argmax'ı c olan U örnekleri; marj m_c = s_c − logΣ_{j≠c} exp(s_j);
  marja göre azalan sırala (eşitlikte U indeksi küçük olan önce); ilk M=16 aday havuzu;
  havuzdan RandomState(k) ile K=8 örnek (yerine koymadan). Aday < 16 ise havuz = adayların tamamı;
  aday < 8 ise hepsi alınır; aday sayısı pseudo_aday_<set>_<sınıf> olarak kaydedilir.
  RandomState(k) her set için yeniden kurulur, sınıflar etiket sırasıyla (0..K-1) çekilir.
Girdi: ALT-1 önbelleği logp_<set>_u2000.npy + data/<set>/unlabeled_2000.jsonl (metin). GOLD DOSYASI AÇILMAZ.
Çıktı: <kok>/<set>/pseudo_llm0_k8_seed{k}.jsonl (+ .meta.json). Varsayılan kok = WS/data (tam önbellekte).
Satır: {"text", "label" (sahte), "label_text", "marj", "u_index", "sha256" (metin)}.

Kullanım (kütüphane olarak hibrit_kos.py çağırır; elle):
  $PY varyantlar/H02_hibrit_pl/pseudo_sec.py --k 0,1,2,3,4 [--onbellek DIR] [--kok DIR]
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "llm_onbellek"))
import ortak_onbellek as oo  # noqa: E402
from ortak_onbellek import ortak  # noqa: E402

K_SINIF_BASI = 8
M_HAVUZ = 16


def pseudo_dosya(kok, st, k):
    return Path(kok) / st / f"pseudo_llm0_k{K_SINIF_BASI}_seed{k}.jsonl"


def sec(st, k, onbellek, K=K_SINIF_BASI, M=M_HAVUZ):
    """→ (satırlar, meta). Deterministik."""
    import numpy as np
    from scipy.special import logsumexp
    ob = Path(onbellek)
    man = oo.manifest_oku(ob, st)
    if not (man and man.get("tamam")):
        raise SystemExit(f"HATA: {st} önbelleği eksik: {ob}")
    Su, iu = oo.onbellek_oku(ob, st, "u2000")
    iu = [int(x) for x in iu]
    u_rows = ortak.jsonl_oku(ortak.DATA / st / "unlabeled_2000.jsonl")
    assert oo.sha256_dosya(ortak.DATA / st / "unlabeled_2000.jsonl") == man["u2000_dosya_sha256"]
    ad = man["etiketler"]
    nK = len(ad)
    arg = Su.argmax(1)
    rng = np.random.RandomState(k)
    satirlar, aday_say = [], {}
    for c in range(nK):
        diger = [j for j in range(nK) if j != c]
        aday = [r for r in range(len(iu)) if arg[r] == c]
        marj = {r: float(Su[r, c] - logsumexp(Su[r, diger])) for r in aday}
        sirali = sorted(aday, key=lambda r: (-marj[r], iu[r]))
        havuz = sirali[:M]
        aday_say[ad[c]] = len(aday)
        if len(havuz) > K:
            secim = sorted(int(x) for x in rng.choice(len(havuz), size=K, replace=False))
            secilen = [havuz[x] for x in secim]
        else:
            secilen = list(havuz)
        for r in secilen:
            t = u_rows[iu[r]]["text"]
            satirlar.append({"text": t, "label": c, "label_text": ad[c], "marj": marj[r], "u_index": iu[r],
                             "sha256": hashlib.sha256(t.encode("utf-8")).hexdigest()})
    meta = {"set": st, "k": k, "K": K, "M": M, "aday_sayisi": aday_say, "n": len(satirlar),
            "n_sinif": {ad[c]: sum(1 for s in satirlar if s["label"] == c) for c in range(nK)},
            "onbellek": str(ob), "onbellek_u_sha256": man["dosya_sha256"].get(f"logp_{st}_u2000.npy"),
            "n_u_onbellek": len(iu), "kural": "ham argmax=c, log-odds marj azalan, ilk M, RandomState(k) ile K"}
    # sızıntı assert'leri: P ∩ val = 0 (metin), P ∩ fewshot (bilgi), P ∩ test = manifest U∩test (test açılmaz)
    vset = {oo.norm(r["text"]) for r in ortak.jsonl_oku(ortak.DATA / st / "val.jsonl")}
    kes_val = sum(1 for s in satirlar if oo.norm(s["text"]) in vset)
    assert kes_val == 0, f"{st}: P_k ∩ val = {kes_val}"
    meta["kesisim_val"] = kes_val
    meta["kesisim_test_manifest_U"] = oo.data_manifest()["setler"][st]["sizinti"]["son_durum"]["unlabeled∩test"]
    assert meta["kesisim_test_manifest_U"] == 0
    return satirlar, meta


def yaz_veya_dogrula(satirlar, meta, yol: Path):
    """Dosya yoksa yazar; varsa içerik aynı mı diye doğrular (H02/H03 aynı P_k — assert)."""
    govde = "".join(json.dumps(s, ensure_ascii=False) + "\n" for s in satirlar).encode("utf-8")
    h = hashlib.sha256(govde).hexdigest()
    yol.parent.mkdir(parents=True, exist_ok=True)
    if yol.exists():
        mevcut = hashlib.sha256(yol.read_bytes()).hexdigest()
        assert mevcut == h, f"P_k dosyası yeniden üretilen ile AYNI DEĞİL: {yol} ({mevcut[:12]} ≠ {h[:12]})"
        durum = "dogrulandi"
    else:
        tmp = yol.with_suffix(".tmp")
        tmp.write_bytes(govde)
        tmp.replace(yol)
        durum = "yazildi"
    meta = dict(meta, sha256=h, dosya=str(yol))
    ortak.atomik_json(yol.with_suffix(".meta.json"), meta)
    return h, durum


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--k", default="0,1,2,3,4")
    ap.add_argument("--setler", default=",".join(ortak.SETLER))
    ap.add_argument("--onbellek", default=str(oo.ONBELLEK_KALICI))
    ap.add_argument("--kok", default=str(ortak.DATA))
    a = ap.parse_args()
    for st in [s for s in a.setler.split(",") if s]:
        for k in [int(x) for x in a.k.split(",") if x != ""]:
            s, meta = sec(st, k, a.onbellek)
            h, durum = yaz_veya_dogrula(s, meta, pseudo_dosya(a.kok, st, k))
            print(f"[pseudo] {st} k={k}: n={meta['n']} {meta['n_sinif']} aday={meta['aday_sayisi']} sha={h[:12]} {durum}")


if __name__ == "__main__":
    main()
