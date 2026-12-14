# -*- coding: utf-8 -*-
"""router.py — H04 (H04_router_q10): güven-kaskadı router, SetFit önce; SF_k maks-olasılığının en düşük
⌊q·N_d⌋ val örneği kalibre LLM bileşenine (H01_k: argmax_c [s_c − b_c^(k)]) devredilir. Eşik ETİKETSİZ:
SF_k'nin val GİRDİLERİ üzerindeki maks-olasılık dağılımının q-kantili (transdüktif toplu-iş istatistiği).

Ebeveyn: baseline_setfit aşama-3 run_k (preds_<set>.jsonl → 'skorlar', DEĞİŞTİRİLMEDEN okunur; yeniden eğitim YOK).
LLM bileşeni: H01_llm_kalib_u400 run_k (preds_<set>.jsonl → 'logp_kalibre'; A1 için 'logp'; A5 için logp − U2000
ortalaması, U2000 = WS/onbellek/llm0 önbelleği). Model çağrısı YOK; son-işlem (< 5 s).

Gold kullanımı: devir kararı yalnız SF 'skorlar'ından verilir. val.jsonl 'label' YALNIZ metrik bloğunda (ve ön-kayıtlı
A4 etiketli-dev referansında, ayrı anahtarla) okunur. Preds dosyalarındaki 'gold' alanı yalnız metrik bloğunda
val.jsonl ile tutarlılık assert'i için okunur.

Kart denetimi (iii) (altyapı): aynı yönlendirme fonksiyonu q=0 → SF_k, q=1 → H01_k val_acc_ort'unu |fark| < 1e-9
vermeli; iki preds dosyasının metin sırası uyuşmalı (assert). Ayrıca router ≤ oracle_k ve sağlık bandı
[SF_k − q, oracle_k] (KIRMIZI/kod hatası yakalayıcı) her set için metrics'e yazılır.

Ablasyonlar (ön-kayıtlı, seçimde KULLANILMAZ; ayrı anahtarlar): A1 abl_ham_q10_*, A2 abl_egri_{kal,ham}_q<ppp>_*,
A3 abl_yuzdelik_*, A4 abl_etiketli_dev_* (leaderboard DIŞI referans; val etiketi kullanır), A5 abl_u2000_*,
A6 oracle_* / router_oracle_bosluk_yakalama*.

Kullanım:
  $PY varyantlar/H04_router/router.py --seed k --q 0.10 --out {RUN_DIR} [--setler sst2] [--llm-kaynak kalibre|ham|u2000]
      [--sf-run RUN] [--llm-run RUN] [--ablasyon-yok]
"""
import argparse
import json
import math
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "llm_onbellek"))
import ortak_onbellek as oo  # noqa: E402
from ortak_onbellek import ortak  # noqa: E402

ortak.ortam_varsayilanlari()
ERISIM = oo.DosyaErisimGunlugu()

H01_RUN = {0: "20261018-135915_H01_llm_kalib_u400_s0", 1: "20261018-135916_H01_llm_kalib_u400_s1",
           2: "20261018-135916_H01_llm_kalib_u400_s2", 3: "20261018-135917_H01_llm_kalib_u400_s3",
           4: "20261018-135917_H01_llm_kalib_u400_s4"}
Q_IZGARA_A2 = [0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.40, 0.50, 1.00]
Q_IZGARA_A4 = [round(0.05 * i, 2) for i in range(11)]          # {0, 0.05, …, 0.50}
A4_BOLME = 20
SF_PARAM, LLM_PARAM = 109486464, 1543714304
LLM_STATU = "H01 İNCELE-teşhisli (e) başarısız; beyanla kullanıldı"


def devir_kumesi(conf, q):
    """⌊q·N⌋ en düşük SF güveni; eşitlik val sırası artan. → (küme, eşik t, sınırda eşit skor sayısı)."""
    N = len(conf)
    n = int(math.floor(q * N + 1e-9))
    sira = sorted(range(N), key=lambda i: (conf[i], i))
    D = set(sira[:n])
    if n == 0:
        return D, float("nan"), 0, 0
    t = conf[sira[n - 1]]
    esit_toplam = sum(1 for c in conf if c == t)
    esit_disarida = sum(1 for i in range(N) if conf[i] == t and i not in D)
    return D, float(t), esit_toplam, esit_disarida


def yonlendir(pred_sf, pred_llm, D):
    return [pred_llm[i] if i in D else pred_sf[i] for i in range(len(pred_sf))]


def acc(gold, pred):
    return sum(int(g == p) for g, p in zip(gold, pred)) / max(1, len(gold))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, required=True, help="k: SF_k ↔ H01 U_k")
    ap.add_argument("--q", type=float, default=0.10)
    ap.add_argument("--setler", default=",".join(ortak.SETLER))
    ap.add_argument("--split", default="val")
    ap.add_argument("--varyant", default="H04_router_q10")
    ap.add_argument("--sf-run", default=None)
    ap.add_argument("--llm-run", default=None)
    ap.add_argument("--llm-kaynak", default="kalibre", choices=["kalibre", "ham", "u2000"])
    ap.add_argument("--onbellek", default=str(oo.ONBELLEK_KALICI))
    ap.add_argument("--ablasyon-yok", action="store_true")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    ortak.test_kilidi(a.split, a.varyant)
    if a.split != "val":
        raise SystemExit("HATA: K4'te yalnız val (test K5'te '-test' varyantıyla)")
    k = a.seed
    sf_run = a.sf_run or oo.EBEVEYN_SF[k]
    llm_run = a.llm_run or H01_RUN[k]
    rd = ortak.run_dir(a.out)
    setler = [s.strip() for s in a.setler.split(",") if s.strip()]
    import numpy as np
    t0 = time.time()
    sf_dir, llm_dir = ortak.WS / "runs" / sf_run, ortak.WS / "runs" / llm_run
    sf_m = json.loads((sf_dir / "metrics.json").read_text(encoding="utf-8"))
    llm_m = json.loads((llm_dir / "metrics.json").read_text(encoding="utf-8"))
    ob = Path(a.onbellek)
    m, alt, ayr = {}, {}, {}
    q0_acc, q1_acc, abl = {}, {}, {}
    cik_top = 0.0
    for st in setler:
        ad = ortak.etiketler(st); K = len(ad)
        sf = ortak.jsonl_oku(sf_dir / f"preds_{st}.jsonl")
        lm = ortak.jsonl_oku(llm_dir / f"preds_{st}.jsonl")
        N = len(sf)
        # --- (iii) metin sırası: SF satır sırası = val sırası; H01 'val_index' ---
        assert len(lm) == N, f"{st}: preds uzunlukları farklı ({N} vs {len(lm)})"
        for i in range(N):
            assert int(lm[i]["val_index"]) == i, f"{st}: H01 preds val_index sırası bozuk (satır {i})"
            assert sf[i]["text"] == lm[i]["text"], f"{st}: satır {i} metni uyuşmuyor"
        conf = [max(float(x) for x in r["skorlar"]) for r in sf]
        pred_sf = [int(r["pred"]) for r in sf]
        Lk = np.array([r["logp_kalibre"] for r in lm], dtype=np.float64)
        Lh = np.array([r["logp"] for r in lm], dtype=np.float64)
        pred_kal = [int(i) for i in Lk.argmax(1)]
        assert pred_kal == [int(r["pred"]) for r in lm], f"{st}: H01 'pred' ≠ argmax(logp_kalibre)"
        pred_ham = [int(i) for i in Lh.argmax(1)]
        # A5: U2000 önseli (deterministik) — ALT-1 önbelleğinden
        Su, _ = oo.onbellek_oku(ob, st, "u2000")
        Sv, iv = oo.onbellek_oku(ob, st, "val")
        assert [int(x) for x in iv] == list(range(N)) and np.abs(Sv - Lh).max() < 1e-12, f"{st}: H01 logp ≠ önbellek"
        Lu = Lh - Su.mean(0)
        pred_u2000 = [int(i) for i in Lu.argmax(1)]
        kaynak_pred = {"kalibre": pred_kal, "ham": pred_ham, "u2000": pred_u2000}
        kaynak_L = {"kalibre": Lk, "ham": Lh, "u2000": Lu}
        pred_llm = kaynak_pred[a.llm_kaynak]
        # --- ANA: devir yalnız SF güveninden ---
        D, t, esit_top, esit_dis = devir_kumesi(conf, a.q)
        pred = yonlendir(pred_sf, pred_llm, D)
        P_llm = oo.softmax_satir(kaynak_L[a.llm_kaynak])
        prob = np.array([P_llm[i] if i in D else np.array(sf[i]["skorlar"], dtype=np.float64) for i in range(N)])
        # q=0 / q=1 özdeşlik yolları (aynı fonksiyon)
        pred_q0 = yonlendir(pred_sf, pred_llm, devir_kumesi(conf, 0.0)[0])
        pred_q1 = yonlendir(pred_sf, pred_llm, devir_kumesi(conf, 1.0)[0])
        # ablasyon tahminleri (etiketsiz kısım)
        if not a.ablasyon_yok:
            egri = {(kay, qq): yonlendir(pred_sf, kaynak_pred[kay], devir_kumesi(conf, qq)[0])
                    for kay in ("kalibre", "ham") for qq in Q_IZGARA_A2}
            pred_a1 = yonlendir(pred_sf, pred_ham, devir_kumesi(conf, a.q)[0])
            pred_a5 = yonlendir(pred_sf, pred_u2000, devir_kumesi(conf, a.q)[0])
            # A3 parametresiz yüzdelik-karşılaştırma (LLM %100 çağrılır)
            srt = np.sort(Lk, 1)
            marj_l = srt[:, -1] - srt[:, -2]
            ps = np.sort(np.clip(np.array([r["skorlar"] for r in sf], dtype=np.float64), 1e-6, None), 1)
            marj_s = np.log(ps[:, -1]) - np.log(ps[:, -2])
            yz_l = np.searchsorted(np.sort(marj_l), marj_l, side="right") / N
            yz_s = np.searchsorted(np.sort(marj_s), marj_s, side="right") / N
            pred_a3 = [pred_kal[i] if (pred_kal[i] != pred_sf[i] and yz_l[i] > yz_s[i]) else pred_sf[i] for i in range(N)]
            a3_llm_secim = sum(1 for i in range(N) if pred_kal[i] != pred_sf[i] and yz_l[i] > yz_s[i])
            a3_ayrisma = sum(1 for i in range(N) if pred_kal[i] != pred_sf[i])
            # A4 için q ızgarası tahminleri (devir etiketsiz; seçim etiketle — referans)
            izg = {qq: yonlendir(pred_sf, pred_kal, devir_kumesi(conf, qq)[0]) for qq in Q_IZGARA_A4}
        # ============ METRİK BLOĞU: gold yalnız burada ============
        val_rows = ortak.jsonl_oku(ortak.DATA / st / "val.jsonl")
        gold = [int(r["label"]) for r in val_rows]
        assert len(gold) == N and all(val_rows[i]["text"] == sf[i]["text"] for i in range(N))
        assert all(int(sf[i]["gold"]) == gold[i] and int(lm[i]["gold"]) == gold[i] for i in range(N))
        ac, f1m, sinif, ent, cog = ortak.metrikler(gold, pred, K)
        ac_sf = acc(gold, pred_sf); ac_kal = acc(gold, pred_kal); ac_llm = acc(gold, pred_llm)
        orc = sum(1 for i in range(N) if gold[i] in (pred_sf[i], pred_llm[i])) / N
        m[f"val_acc_{st}"] = ac
        m[f"h04_val_acc_{st}"] = ac
        m[f"val_f1macro_{st}"] = f1m
        m[f"n_val_{st}"] = N
        m[f"val_cogunluk_orani_{st}"] = cog
        m[f"val_tahmin_entropi_{st}"] = ent
        m[f"sf_val_acc_{st}"] = ac_sf
        m[f"llm_val_acc_{st}"] = ac_llm
        m[f"h04_delta_{st}"] = ac - ac_sf
        m[f"oracle_val_acc_{st}"] = orc
        m[f"router_oracle_bosluk_yakalama_{st}"] = (ac - ac_sf) / (orc - ac_sf) if orc > ac_sf else float("nan")
        m[f"router_esik_{st}"] = t
        m[f"router_esik_esit_skor_{st}"] = esit_top
        m[f"router_esik_esit_disarida_{st}"] = esit_dis
        m[f"router_devir_n_{st}"] = len(D)
        m[f"router_devir_orani_{st}"] = len(D) / N
        m[f"router_degisen_tahmin_n_{st}"] = sum(1 for i in D if pred_llm[i] != pred_sf[i])   # plasebo yakalayıcı
        say = {"sf1_l1": 0, "sf1_l0_zararli": 0, "sf0_l1_yararli": 0, "sf0_l0": 0}
        for i in D:
            s_ok, l_ok = pred_sf[i] == gold[i], pred_llm[i] == gold[i]
            say["sf1_l1" if s_ok and l_ok else "sf1_l0_zararli" if s_ok else "sf0_l1_yararli" if l_ok else "sf0_l0"] += 1
        for kk, v in say.items():
            m[f"router_devir_{st}_{kk}"] = v
        yz = say["sf0_l1_yararli"] + say["sf1_l0_zararli"]
        m[f"router_devir_isabet_{st}"] = say["sf0_l1_yararli"] / yz if yz else float("nan")
        m[f"router_devir_sf_dogruluk_{st}"] = (say["sf1_l1"] + say["sf1_l0_zararli"]) / max(1, len(D))
        m[f"router_devir_llm_dogruluk_{st}"] = (say["sf1_l1"] + say["sf0_l1_yararli"]) / max(1, len(D))
        m[f"val_ece_{st}"] = oo.ece10(prob, gold)
        m[f"val_tv_{st}"] = oo.tv_mesafe(pred, gold, K)
        m[f"sf_val_tv_{st}"] = oo.tv_mesafe(pred_sf, gold, K)
        m[f"sf_val_ece_{st}"] = oo.ece10(np.array([r["skorlar"] for r in sf], dtype=np.float64), gold)
        # maliyet (M7)
        sf_ms, llm_ms = float(sf_m[f"ornek_basina_ms_{st}"]), float(llm_m[f"ornek_basina_ms_{st}"])
        m[f"sf_ornek_basina_ms_{st}"] = sf_ms
        m[f"llm_ornek_basina_ms_{st}"] = llm_ms
        m[f"router_ornek_basina_ms_{st}"] = sf_ms + (len(D) / N) * llm_ms
        m[f"ornek_basina_ms_{st}"] = m[f"router_ornek_basina_ms_{st}"]
        cik_top += N * m[f"router_ornek_basina_ms_{st}"] / 1000
        # dağılımlar (ayrıntı dosyası)
        ayr[st] = {"devir_gold_dagilim": {ad[c]: sum(1 for i in D if gold[i] == c) for c in range(K)},
                   "devir_sfpred_dagilim": {ad[c]: sum(1 for i in D if pred_sf[i] == c) for c in range(K)},
                   "devir_llmpred_dagilim": {ad[c]: sum(1 for i in D if pred_llm[i] == c) for c in range(K)},
                   "val_gold_dagilim": {ad[c]: sum(1 for g in gold if g == c) for c in range(K)},
                   "yanlis_secim": say, "esik": t}
        for c, x in enumerate(sinif):
            if x == x:
                alt[f"{st}_{ad[c]}"] = x
        # (iii) özdeşlikler + KIRMIZI
        q0_acc[st], q1_acc[st] = acc(gold, pred_q0), acc(gold, pred_q1)
        m[f"denetim_oracle_ihlal_{st}"] = 1 if ac > orc + 1e-12 else 0
        m[f"denetim_saglik_bandi_ihlal_{st}"] = 0 if (ac_sf - a.q - 1e-12 <= ac <= orc + 1e-12) else 1
        m[f"denetim_devir_orani_sapma_{st}"] = abs(len(D) / N - a.q)
        # ablasyonlar (metrik)
        if not a.ablasyon_yok:
            for (kay, qq), pp in egri.items():
                abl.setdefault(f"abl_egri_{kay[:3]}_q{int(round(qq*100)):03d}", {})[st] = acc(gold, pp)
            abl.setdefault("abl_ham_q10", {})[st] = acc(gold, pred_a1)
            abl.setdefault("abl_u2000_q10", {})[st] = acc(gold, pred_a5)
            abl.setdefault("abl_u2000_llm_tek", {})[st] = acc(gold, pred_u2000)
            abl.setdefault("abl_ham_llm_tek", {})[st] = acc(gold, pred_ham)
            abl.setdefault("abl_kal_llm_tek", {})[st] = ac_kal
            abl.setdefault("abl_yuzdelik", {})[st] = acc(gold, pred_a3)
            abl.setdefault("abl_oracle_ham", {})[st] = sum(1 for i in range(N) if gold[i] in (pred_sf[i], pred_ham[i])) / N
            m[f"abl_yuzdelik_llm_secim_{st}"] = a3_llm_secim
            m[f"abl_yuzdelik_ayrisma_{st}"] = a3_ayrisma
            m[f"abl_yuzdelik_ornek_basina_ms_{st}"] = sf_ms + llm_ms
            # A4: etiketli-dev referansı (val etiketi kullanır; leaderboard/karar DIŞI)
            dogru = {qq: np.array([int(gold[i] == izg[qq][i]) for i in range(N)]) for qq in Q_IZGARA_A4}
            sin = sorted(set(gold))
            accs, qsec = [], []
            nA_top = 0
            for r in range(A4_BOLME):
                rs = np.random.RandomState(2000 + r)
                A = []
                for c in sin:
                    ix = np.array([i for i in range(N) if gold[i] == c])
                    ix = ix[rs.permutation(len(ix))]
                    A.extend(ix[: len(ix) // 2].tolist())
                maskA = np.zeros(N, dtype=bool); maskA[A] = True
                maskB = ~maskA

                def sec(mask):
                    best = max(Q_IZGARA_A4, key=lambda qq: (dogru[qq][mask].sum(), -qq))
                    return best
                qA, qB = sec(maskA), sec(maskB)
                accs.append((dogru[qA][maskB].sum() + dogru[qB][maskA].sum()) / N)
                qsec += [qA, qB]
                nA_top += int(maskA.sum())
            abl.setdefault("abl_etiketli_dev", {})[st] = float(np.mean(accs))
            m[f"abl_etiketli_dev_val_acc_std_{st}"] = float(np.std(accs))
            m[f"abl_etiketli_dev_q_ort_{st}"] = float(np.mean(qsec))
            m[f"abl_etiketli_dev_n_etiket_{st}"] = nA_top / A4_BOLME
        ortak.progress(rd, adim=len(m), set=st, asama="degerlendirme", val_acc=ac, val_sans_ustu=ac - ortak.SANS[st])
        print(f"[H04 k={k} q={a.q} llm={a.llm_kaynak}] {st}: SF {ac_sf:.4f} → router {ac:.4f} (Δ {100*(ac-ac_sf):+.2f}) "
              f"LLM {ac_llm:.4f} oracle {orc:.4f} devir={len(D)}/{N} t={t:.6f} eşit={esit_top}/{esit_dis} "
              f"yararlı={say['sf0_l1_yararli']} zararlı={say['sf1_l0_zararli']}")
    # --- ortalamalar ---
    S = len(setler)
    ortak.ortalama_ekle(m, setler)
    m["h04_val_acc_ort"] = m["val_acc_ort"]
    m["sf_val_acc_ort"] = sum(m[f"sf_val_acc_{s}"] for s in setler) / S
    m["llm_val_acc_ort"] = sum(m[f"llm_val_acc_{s}"] for s in setler) / S
    m["oracle_val_acc_ort"] = sum(m[f"oracle_val_acc_{s}"] for s in setler) / S
    m["h04_delta_ort"] = m["val_acc_ort"] - m["sf_val_acc_ort"]
    m["router_oracle_bosluk_yakalama"] = (m["val_acc_ort"] - m["sf_val_acc_ort"]) / (m["oracle_val_acc_ort"] - m["sf_val_acc_ort"]) \
        if m["oracle_val_acc_ort"] > m["sf_val_acc_ort"] else float("nan")
    for ad_, d in abl.items():
        for s, v in d.items():
            m[f"{ad_}_val_acc_{s}"] = v
        m[f"{ad_}_val_acc_ort"] = sum(d.values()) / len(d)
    # (iii) denetim: q=0 → SF_k, q=1 → LLM bileşeni (H01_k) birebir
    q0_ort = sum(q0_acc.values()) / S; q1_ort = sum(q1_acc.values()) / S
    tam = set(setler) == set(ortak.SETLER)
    sf_ref = sf_m["val_acc_ort"] if tam else sum(sf_m[f"val_acc_{s}"] for s in setler) / S
    llm_ref = (llm_m["val_acc_ort"] if tam else sum(llm_m[f"val_acc_{s}"] for s in setler) / S)
    m["denetim_q0_sf_fark"] = abs(q0_ort - sf_ref)
    m["denetim_q1_h01_fark"] = abs(q1_ort - llm_ref) if a.llm_kaynak == "kalibre" else float("nan")
    m["denetim_metin_sira_uyum"] = 1
    m["denetim_iii_gecti"] = int(m["denetim_q0_sf_fark"] < 1e-9 and (a.llm_kaynak != "kalibre" or m["denetim_q1_h01_fark"] < 1e-9))
    m["denetim_oracle_ihlal"] = sum(m[f"denetim_oracle_ihlal_{s}"] for s in setler)
    m["denetim_saglik_bandi_ihlal"] = sum(m[f"denetim_saglik_bandi_ihlal_{s}"] for s in setler)
    m["denetim_devir_orani_sapma_max"] = max(m[f"denetim_devir_orani_sapma_{s}"] for s in setler)
    # meta + maliyet
    m["router_llm_cagri_orani"] = a.q
    m["router_kalib_tek_sefer_llm_cagri_set_basi"] = oo.U_BLOK
    m["router_kalib_tek_sefer_sn"] = float(llm_m.get("kalib_ek_cikarim_sn", float("nan")))
    m["q"] = a.q
    m["llm_kaynak"] = a.llm_kaynak
    m["sf_run"] = sf_run
    m["llm_run"] = llm_run
    m["llm_bilesen_statusu"] = LLM_STATU
    m["seed"] = k
    m["egitim_sure_sn"] = float(sf_m.get("egitim_sure_sn", 0.0))    # sistem SF_k eğitimini içerir (ebeveynle aynı)
    m["cikarim_sure_sn"] = round(cik_top, 2)                          # SF tümü + devredilen LLM çağrıları (ebeveyn ms'lerinden)
    m["son_islem_sure_sn"] = round(time.time() - t0, 3)
    m["param_sayisi"] = SF_PARAM + LLM_PARAM
    m["cihaz"] = ortak.CIHAZ
    m["denetim_gold_dosya_erisim"] = ERISIM.gold_sayisi()
    m["denetim_test_dosya_erisim"] = ERISIM.test_sayisi()
    m["alt_grup"] = alt
    ortak.atomik_json(rd / "router_ayrinti.json", ayr)
    ortak.atomik_json(rd / "dosya_erisim.json", {"acilan_data_dosyalari": ERISIM.acilan})
    ortak.atomik_json(rd / "metrics.json", m)
    print(f"[H04 k={k}] val_acc_ort SF {m['sf_val_acc_ort']:.4f} → {m['val_acc_ort']:.4f} (Δ {100*m['h04_delta_ort']:+.2f}) "
          f"oracle {m['oracle_val_acc_ort']:.4f} | (iii) q0 fark={m['denetim_q0_sf_fark']:.1e} q1 fark={m['denetim_q1_h01_fark']:.1e} "
          f"geçti={m['denetim_iii_gecti']} | gold_erişim={m['denetim_gold_dosya_erisim']} → {rd / 'metrics.json'}")
    if not m["denetim_iii_gecti"] or m["denetim_oracle_ihlal"]:
        print("[H04] DUR: altyapı denetimi (iii) ya da oracle ihlali — teşhis, -v2")
        sys.exit(4)


if __name__ == "__main__":
    main()
