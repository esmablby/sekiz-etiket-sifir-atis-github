# -*- coding: utf-8 -*-
"""kuyruk_kur.py — K5 test kuyruğunu (kuyruk/k5-test.jsonl) `kuyruk.py ekle` ile, ön-kayıtlı beklenti
(kuyruk/k5-test.beklenti.json) ve kural (kuyruk/k5-test.kural.json) dosyalarıyla birlikte BİR KEZ kurar.
Var olan kuyruk/beklenti dosyasının ÜZERİNE YAZMAZ. Test verisine dokunmaz (bantlar beklenti_bantlari.json'dan, val'den).
Kullanım: $PY varyantlar/K5_test/kuyruk_kur.py
"""
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
WS = HERE.parents[1]
SK = WS.parents[1] / ".claude" / "skills" / "konudan-makale" / "scripts"
AD = "k5-test"
PY = sys.executable
K5 = WS / "varyantlar" / "K5_test"
ONB = WS / "onbellek"
KURAL = WS / "kuyruk" / f"{AD}.kural.json"
BEK = WS / "kuyruk" / f"{AD}.beklenti.json"
JSONL = WS / "kuyruk" / f"{AD}.jsonl"

SHA = {"v1": "f957129e65052d1381c403ae149353f6fc420b64ff3b587c6f1c66d7a25433e5",
       "v2": "73a16980f4bf0f9e8d0ab322a862271c731d5378982ce9d75fcf26f329820097",
       "v3": "d90732ff38251815e295917892817c5fba6455aff9bc1e7c0f1bfb1ea4cc1631",
       "v4": "36936b951a311bd4ff87a20801fd96858b97072b3f31165a0087054f1f1f44e2",
       "v5": "62c22fa9fa8d6471a725b97cf3bfe603c816bbb7fd6b64ad341a9e54101ccef6"}
EB_SF = {0: "20261018-031643_baseline_setfit_s0", 1: "20261018-034512_baseline_setfit_s1",
         2: "20261018-040929_baseline_setfit_s2", 3: "20261018-043535_baseline_setfit_s3",
         4: "20261018-045821_baseline_setfit_s4"}
EB_H03 = {0: "20261018-174818_H03_sifir_etiket_pl8_s0", 1: "20261018-180934_H03_sifir_etiket_pl8_s1",
          2: "20261018-183136_H03_sifir_etiket_pl8_s2", 3: "20261018-185218_H03_sifir_etiket_pl8_s3",
          4: "20261018-191154_H03_sifir_etiket_pl8_s4"}
EB_H01 = {0: "20261018-135915_H01_llm_kalib_u400_s0", 1: "20261018-135916_H01_llm_kalib_u400_s1",
          2: "20261018-135916_H01_llm_kalib_u400_s2", 3: "20261018-135917_H01_llm_kalib_u400_s3",
          4: "20261018-135917_H01_llm_kalib_u400_s4"}
EB_LLM0 = "20261018-052349_baseline_llm0_s0"
EB_H05 = {2: "20261018-213451_H05_prompt_v2_s0", 3: "20261019-001413_H05_prompt_v3_s0",
          4: "20261019-005627_H05_prompt_v4_s0", 5: "20261019-015540_H05_prompt_v5_s0"}


def ekle(asama, varyant, seed, etiket, hipotez, ebeveyn, dk, komut):
    cmd = [PY, str(SK / "kuyruk.py"), "--kok", str(WS), "ekle", AD, "--asama", str(asama), "--varyant", varyant,
           "--seed", str(seed), "--etiket", etiket, "--hipotez", hipotez, "--ebeveyn", ebeveyn,
           "--zaman-siniri-dk", str(dk), "--kural", str(KURAL), "--"] + [str(x) for x in komut]
    subprocess.run(cmd, check=True)


def sf(asama, mod, s, setler=None, limit=0, etiket_oku=0, dk=90):
    var = "baseline_setfit-test" if mod == "setfit" else "H03_sifir_etiket_pl8-test"
    k = [PY, K5 / "sf_test_kos.py", "--mod", mod, "--seed", s, "--varyant", var, "--test-etiket", etiket_oku,
         "--out", "{RUN_DIR}"]
    if setler:
        k += ["--setler", setler]
    if limit:
        k += ["--test-limit", limit]
    if asama < 3:
        k += ["--ckpt-alt", f"duman_{AD}_a{asama}\\{var}"]
    et = (f"K5 {'aşama-3 TAM TEST' if etiket_oku else f'aşama {asama} etiketsiz denetim'}: "
          f"{'SF-8' if mod == 'setfit' else 'H03 sıfır-etiket'} s{s} yeniden eğitim + val yeniden-üretim"
          + (f" ({setler}, test metni {limit}/set)" if setler else " + test + ckpt"))
    ekle(asama, var, s, et, "K5" if mod == "setfit" else "H03", (EB_SF if mod == "setfit" else EB_H03)[s], dk, k)


def llm(asama, v, obt, valn, limit=0, etiket_oku=0, dk=60):
    prm = WS / "scripts" / "prompts" / "prompt_v1.json" if v == 1 else WS / "varyantlar" / "H05_prompt" / f"prompt_v{v}.json"
    var = "baseline_llm0-test" if v == 1 else f"H05_prompt_v{v}-test"
    k = [PY, K5 / "llm_test_skor.py", "--prompt", prm, "--sha", SHA[f"v{v}"], "--varyant", var,
         "--kol", "llm1" if v == 1 else f"p{v}", "--onbellek-val", ONB / ("llm0" if v == 1 else f"llm0_p{v}"),
         "--test-etiket", etiket_oku, "--val-denetim-n", valn, "--out", "{RUN_DIR}"]
    if obt:
        k += ["--onbellek-test", obt]
    if v != 1:
        k += ["--ag-alt1000"]
    if limit:
        k += ["--test-limit", limit]
    if asama == 3:
        k += ["--devam"]
    et = (f"K5 {'aşama-3 TAM TEST' if etiket_oku else f'aşama {asama} etiketsiz denetim'}: LLM prompt v{v} "
          f"{'4 set tam test' if v == 1 else 'SST-2/CR/TREC tam + AG alt1000'} ham+kal(U0[:100]); val yeniden-üretim {valn}/set"
          + (f"; test metni {limit}/set" if limit else ""))
    ekle(asama, var, 0, et, "K5" if v == 1 else "H05", EB_LLM0 if v == 1 else EB_H05[v], dk, k)


def h01(asama, kk, obt, etiket_oku=0):
    k = [PY, K5 / "h01_test.py", "--alt-kume", kk, "--seed", kk, "--varyant", "H01_llm_kalib_u400-test",
         "--onbellek-test", obt, "--test-etiket", etiket_oku, "--out", "{RUN_DIR}"]
    et = (f"K5 {'aşama-3 TAM TEST' if etiket_oku else f'aşama {asama} etiketsiz denetim'}: H01 kalibre U{kk} "
          f"(son-işlem, v1 test önbelleği)")
    ekle(asama, "H01_llm_kalib_u400-test", kk, et, "H01", EB_H01[kk], 10, k)


def main():
    for p in (JSONL, BEK, KURAL):
        if p.exists():
            raise SystemExit(f"HATA: {p} zaten var — ön-kayıt üzerine yazılmaz")
    KURAL.write_text(json.dumps({"nan_kes": True, "min_adim": 0, "sabit_sn": 3600}), encoding="utf-8")
    BEK.write_text(json.dumps(beklenti(), ensure_ascii=False, indent=2), encoding="utf-8")
    a1 = ONB / "k5_duman" / "a1_v1"
    a2 = ONB / "k5_duman" / "a2_v1"
    # ---- AŞAMA 1: duman (test etiketi OKUNMAZ) ----
    sf(1, "setfit", 0, "sst2", 20, dk=20)
    sf(1, "sifir_etiket", 0, "sst2", 20, dk=15)
    llm(1, 1, a1, 8, 8, dk=15)
    h01(1, 0, a1)
    llm(1, 2, None, 4, 4, dk=15)
    # ---- AŞAMA 2: ön-uçuş, bütün kollar (test etiketi OKUNMAZ) ----
    sf(2, "setfit", 0, "cr,trec", 100, dk=30)
    sf(2, "setfit", 1, "cr,trec", 100, dk=30)
    sf(2, "sifir_etiket", 0, "cr,trec", 100, dk=25)
    sf(2, "sifir_etiket", 1, "cr,trec", 100, dk=25)
    llm(2, 1, a2, 50, 25, dk=30)
    h01(2, 0, a2)
    h01(2, 1, a2)
    llm(2, 3, None, 12, 25, dk=20)
    llm(2, 5, None, 12, 25, dk=20)
    llm(2, 4, None, 12, 25, dk=20)
    llm(2, 2, None, 12, 25, dk=30)
    # ---- AŞAMA 3: TAM — TEST ETİKETİNİ OKUYAN İLK VE TEK KOŞUMLAR ----
    for s in range(5):
        sf(3, "setfit", s, etiket_oku=1, dk=90)
    for s in range(5):
        sf(3, "sifir_etiket", s, etiket_oku=1, dk=75)
    llm(3, 1, ONB / "llm0_test", 100, etiket_oku=1, dk=480)
    for kk in range(5):
        h01(3, kk, ONB / "llm0_test", etiket_oku=1)
    llm(3, 3, ONB / "llm0_p3_test", 50, etiket_oku=1, dk=150)
    llm(3, 5, ONB / "llm0_p5_test", 50, etiket_oku=1, dk=150)
    llm(3, 4, ONB / "llm0_p4_test", 50, etiket_oku=1, dk=180)
    llm(3, 2, ONB / "llm0_p2_test", 50, etiket_oku=1, dk=420)
    subprocess.run([PY, str(SK / "kuyruk.py"), "--kok", str(WS), "liste"], check=False)


def r(metrik, alt, ust, kaynak):
    return {"tur": "ikincil_aralik", "metrik": metrik, "alt": alt, "ust": ust, "kaynak": kaynak}


def beklenti():
    B = json.loads((HERE / "beklenti_bantlari.json").read_text(encoding="utf-8"))
    SET = ["sst2", "cr", "trec", "agnews"]
    SANS = {"sst2": 0.5, "cr": 0.5, "trec": 1 / 6, "agnews": 0.25}
    KIR = {"sst2": 0.950, "cr": 0.924, "trec": 0.974, "agnews": 0.938}
    KB = "K5 bandı: merkez = kolun val değeri (aşama-3), ±3·sqrt(σ_seed²(1+1/n) + c(1−c)/n_val + c(1−c)/n_test), [şans, KIRMIZI] ile kırpık (varyantlar/K5_test/beklenti_uret.py → beklenti_bantlari.json)"
    ortak_mek = [
        r("denetim_etiketli_testjsonl_erisim_tahmin_sonu", 0, 0, "K5 test disiplini: bütün tahminler data/<set>/test_metin.jsonl'dan (etiketsiz) üretilir; test.jsonl (etiketli) tahminler bitmeden açılmaz (audit hook)"),
        r("sf_valrep_uyum_min", 0.99, 1.0, "şef K5 kapsamı (SF ≥ 0.99); ölçülen determinizm: k3-baseline aşama 1/2 vs aşama 3 s0 val preds 500/301/500/500 bit-aynı, maxdp 0"),
        r("h03_valrep_uyum_min", 0.99, 1.0, "aynı; tur1 H03 s0 aşama 2 vs 3: 100/100 × 4 set, maxdp 1e-6"),
        r("llm1_valrep_uyum_min", 1.0, 1.0, "şef K5 kapsamı (LLM 1.0); tur1-alt1 val argmax uyumu 1.0000, tur2 G1 1.000"),
        r("p2_valrep_uyum_min", 1.0, 1.0, "aynı (H05 G1)"), r("p3_valrep_uyum_min", 1.0, 1.0, "aynı"),
        r("p4_valrep_uyum_min", 1.0, 1.0, "aynı"), r("p5_valrep_uyum_min", 1.0, 1.0, "aynı"),
        r("h01_valrep_uyum_min", 1.0, 1.0, "H01 son-işlem deterministik (aynı önbellek, aynı önsel)"),
        r("llm1_valrep_maxdlogp", 0.0, 1e-3, "tur2 _g1_notu: toplu-iş bileşimi farkı ≤ 1.34e-4 gözlendi; argmax uyumu asıl ölçüt, 1e-3 üstü = puanlama yolu farkı"),
        r("p2_valrep_maxdlogp", 0.0, 1e-3, "aynı"), r("p3_valrep_maxdlogp", 0.0, 1e-3, "aynı"),
        r("p4_valrep_maxdlogp", 0.0, 1e-3, "aynı"), r("p5_valrep_maxdlogp", 0.0, 1e-3, "aynı"),
        r("ckpt_yeniden_yukleme_maxdp", 0.0, 1e-6, "kaydedilen model = değerlendirilen model (duman: 0.0)"),
        r("k5_kanca_maxfark", 0.0, 1e-5, "yakalanan model = rakip kodunun değerlendirdiği model (duman: 2.7e-7, batch 8 vs 64)"),
        r("denetim_gold_dosya_erisim", 0, 0, "H03.md Sızıntı (hibrit_kos audit hook)"),
    ] + [r(f"testmetin_proba_sonlu_{s}", 1, 1, "mekanik: sonlu olasılık") for s in SET] \
      + [r(f"testmetin_logp_sonlu_{s}", 1, 1, "mekanik: sonlu log-olasılık") for s in SET]
    etiketsiz = [r("denetim_etiketli_testjsonl_erisim", 0, 0, "ŞEF TALİMATI: aşama 1–2 test etiketine DOKUNMAZ (test.jsonl hiç açılmaz)"),
                 r("k5_etiket_okundu", 0, 0, "aynı")]
    yigilma = [r(f"testmetin_cogunluk_orani_{s}", 0.0, 0.95, "tek-etiket yığılması (tur2 beklentisiyle aynı eşik; k3-baseline aşama-2 arızası 0.98); etiketsiz tahmin dağılımı, n ≥ 25") for s in SET] \
        + [r(f"kal_testmetin_cogunluk_orani_{s}", 0.0, 0.95, "aynı (kalibre)") for s in SET]
    a3 = list(ortak_mek) + yigilma + [
        r("denetim_etiketli_testjsonl_erisim", 1, 4, "aşama 3: test.jsonl yalnız metrik için, set başına bir kez (audit hook benzersiz yol sayar; 4 set → 4, tek set → 1)"),
        r("k5_etiket_okundu", 1, 1, "aşama 3 tam test"),
    ]
    for s in SET:
        a3.append(r(f"test_acc_{s}", SANS[s], KIR[s], f"şans / KIRMIZI tam-FT tavanı (tur1–2 kartlarıyla aynı: SST-2 0.950, CR 0.924, TREC 0.974, AG 0.938)"))
        a3.append(r(f"kal_test_acc_{s}", SANS[s], KIR[s], "aynı (kalibre)"))
        a3.append(r(f"test_cogunluk_orani_{s}", 0.0, 0.95, "tek-etiket yığılması (tur2 ile aynı)"))
        a3.append(r(f"kal_test_cogunluk_orani_{s}", 0.0, 0.95, "aynı"))
    a3 += [r("test_acc_agnews_alt1000", 0.25, 0.938, "şans / KIRMIZI AG"), r("kal_test_acc_agnews_alt1000", 0.25, 0.938, "aynı"),
           r("test_cogunluk_orani_agnews_alt1000", 0.0, 0.95, "yığılma"), r("kal_test_cogunluk_orani_agnews_alt1000", 0.0, 0.95, "yığılma")]

    def bant_kurallari(kol, ad, on=""):
        b = B[ad]
        out = [r(f"{kol}_{on}test_acc_{s}", b["bant"][s][0], b["bant"][s][1],
                 f"{KB}; val {ad} {s} = {b['val'][s][0]} (σ {b['val'][s][1]}, n {b['val'][s][2]})") for s in SET]
        return out, b

    for kol, ad in (("sf", "SF"), ("h03", "H03"), ("h01", "H01")):
        rr, b = bant_kurallari(kol, ad)
        a3 += rr
        a3.append(r(f"{kol}_test_acc_ort", b["bant_ort"][0], b["bant_ort"][1], f"{KB}; val ort {b['val']['ort'][0]} ± {b['val']['ort'][1]}"))
        a3.append(r(f"{kol}_test_acc_agnews_alt1000", b["bant_agnews_alt1000"][0], b["bant_agnews_alt1000"][1], f"{KB}; n_test 1000"))
    rr, b = bant_kurallari("h01", "v1_ham", on="ham_")
    a3 += [dict(x, metrik=x["metrik"].replace("h01_ham_test_acc", "h01_test_ham_acc")) for x in rr]
    for kol, ham, kal in (("llm1", "v1_ham", "v1_kal"), ("p2", "v2_ham", "v2_kal"), ("p3", "v3_ham", "v3_kal"),
                          ("p4", "v4_ham", "v4_kal"), ("p5", "v5_ham", "v5_kal")):
        for ad, on in ((ham, ""), (kal, "kal_")):
            b = B[ad]
            for s in SET:
                m_ = f"{kol}_{on}test_acc_{s}" if (kol == "llm1" or s != "agnews") else f"{kol}_{on}test_acc_agnews_alt1000"
                a3.append(r(m_, b["bant"][s][0], b["bant"][s][1], f"{KB}; val {ad} {s} = {b['val'][s][0]} (deterministik; n_test {'1000' if m_.endswith('alt1000') else 'tam'})"))
            a3.append(r(f"{kol}_{on}test_acc_ort", b["bant_ort"][0], b["bant_ort"][1],
                        f"{KB}; val {ad} ort {b['val']['ort'][0]}" + ("" if kol == "llm1" else " (AG alt1000 ile)")))
            if kol == "llm1":
                a3.append(r(f"llm1_{on}test_acc_agnews_alt1000", b["bant_agnews_alt1000"][0], b["bant_agnews_alt1000"][1], f"{KB}; n_test 1000"))
    return {
        "_aciklama": ("ÖN-KAYIT (2026-10-19, deney-yurutucu, K5 test kuyruğu): kuyruk k5-test başlatılmadan ÖNCE, test kilidi AÇILMADAN yazıldı; "
                      "koşum sonrası değiştirilmez. TEST ETİKETİ DİSİPLİNİ: (1) Aşama 1 (duman) ve aşama 2 (ön-uçuş) test etiketine DOKUNMAZ: "
                      "tahminler etiketsiz data/<set>/test_metin.jsonl'dan (yalnız 'text'; varyantlar/K5_test/test_hazirla.py, sha256 test_metin_manifest.json) "
                      "üretilir, data/<set>/test.jsonl hiç açılmaz (--test-etiket 0; audit hook metriği denetim_etiketli_testjsonl_erisim = 0 ve k5_etiket_okundu = 0 "
                      "bu iki aşamanın kapı kuralıdır). Bu aşamalar yalnız VAL yeniden-üretimini (val preds ↔ aşama-3 ebeveyn preds / val önbelleği) ve etiketsiz "
                      "test-metni boru hattını (sonlu olasılık, tahmin dağılımı/tek-etiket yığılması, ckpt kaydet-yükle eşitliği) sınar; hiçbir test doğruluğu "
                      "hesaplanmaz. (2) Test etiketini okuyan İLK VE TEK koşumlar aşama-3 satırlarıdır (--test-etiket 1); onlarda da test.jsonl yalnız bütün "
                      "tahminler diske yazıldıktan sonra açılır (denetim_etiketli_testjsonl_erisim_tahmin_sonu = 0). (3) AG alt1000 test açılmadan, tabakasız "
                      "(etiket okunmadan) seed 1234 ile seçildi ve donduruldu: data/agnews/test_alt1000_idx.json sha256 "
                      "0e7a7a6c7cf4877f1abe99169fe43147dac1b3f1932bd8bc99b3f93d16e003e3. (4) Aşama-3 kapısını kuyruk koşmaz (son aşama); şef elle "
                      "beklenti_kontrol.py --asama 3 çalıştırır. Aşama-3 test bantlarının ihlali İNCELE demektir (sızıntı/protokol/yeniden-üretim teşhisi), "
                      "SONUÇ YİNE RAPORLANIR: test bir kez açıldı, teste bakıp yeniden koşum/ayar YASAK (dongu-pipeline K5.2). Kaynaklar: orkestrasyon_durumu.md "
                      "2026-10-19 03:20 K4→K5 kararı, sonuclar/tahlil-tur2.md §6, sonuclar/k5-test-plani.md."),
        "_bant_yontemi": KB + ". z=3 seçimi: tek koşum başına ~%0.3 yanlış alarm; val→test dağılım kayması bu modele dahil DEĞİL (kayma = bulgu, İNCELE).",
        "_anahtar_notu": "ikincil_aralik metriği taşıyan HER koşuma uygulanır → doğruluk bantları kola özgü kopyalar üzerinden: sf_, h03_, h01_, llm1_, p2_..p5_ (k5_ortak.kol_kopya). Genel test_acc_* kuralları yalnız şans/KIRMIZI tavanı.",
        "_sure_tahmini": "aşama 1 ≈ 0.25 sa, aşama 2 ≈ 1.2 sa, aşama 3 ≈ 21.1 sa (SF 5×41 dk, H03 5×34 dk, v1 5.6 sa, H01 <1 dk, v3 1.3, v5 1.5, v4 1.8, v2 4.7 sa) → toplam ≈ 22.5 CPU-sa",
        "metrik": "val_acc_ort",
        "yon": "max",
        "asama": {
            "1": {"aciklama": "DUMAN (etiketsiz): SF s0 sst2 + H03 s0 sst2 (tam eğitim, tam val, test metni 20) · LLM v1 (val 8/set, test metni 8/set → onbellek/k5_duman/a1_v1) · H01 k0 (a1 önbelleği) · v2 (çok-jetonlu yol; val 4, test 4, AG alt1000 yolu).",
                  "kurallar": [{"tur": "sonlu"}, {"tur": "aralik", "alt": 0.0, "ust": 1.0, "kaynak": "metrik tanımı"},
                               {"tur": "min_kosum", "n": 5}] + ortak_mek + etiketsiz},
            "2": {"aciklama": "ÖN-UÇUŞ (etiketsiz, bütün kollar): SF s0,s1 ve H03 s0,s1 (cr,trec; tam eğitim, tam val, test metni 100/set) · LLM v1 (val 50/set, test metni 25/set → a2) · H01 k0,k1 · v3, v5, v4, v2 (val 12/set, test metni 25/set, AG alt1000 yolu).",
                  "kurallar": [{"tur": "sonlu"}, {"tur": "farkli_seedler_farkli"},
                               {"tur": "aralik", "alt": 0.0, "ust": 1.0, "kaynak": "metrik tanımı"},
                               {"tur": "min_kosum", "n": 11}] + ortak_mek + etiketsiz + yigilma},
            "3": {"aciklama": "TAM TEST (test etiketini okuyan ilk ve tek koşumlar): SF-8 s0–s4 → H03 s0–s4 → LLM v1 tam test (önbellek onbellek/llm0_test) → H01 k0–k4 (son-işlem) → v3, v5, v4, v2 (SST-2/CR/TREC tam + AG alt1000; önbellek onbellek/llm0_p{k}_test). Kapı şef tarafından elle; ihlal = İNCELE, sonuç raporlanır.",
                  "kurallar": [{"tur": "sonlu"}, {"tur": "farkli_seedler_farkli"},
                               {"tur": "min_kosum", "n": 20},
                               {"tur": "aralik", "varyant": "baseline_setfit-test", "alt": 0.8336, "ust": 0.8536, "kaynak": "val yeniden-üretim: aşama-3 baseline_setfit val_acc_ort 0.8436; uyum ≥ 0.99 → |Δ| ≤ 0.01"},
                               {"tur": "aralik", "varyant": "H03_sifir_etiket_pl8-test", "alt": 0.7998, "ust": 0.8198, "kaynak": "val yeniden-üretim: tur1 H03 val_acc_ort 0.8098 ± 0.01"},
                               {"tur": "aralik", "varyant": "H01_llm_kalib_u400-test", "alt": 0.782, "ust": 0.802, "kaynak": "val yeniden-üretim: tur1 H01 val_acc_ort 0.7920 ± 0.01"},
                               {"tur": "aralik", "varyant": "baseline_llm0-test", "alt": 0.404, "ust": 0.95, "kaynak": "val_acc_ort burada val'in tabakalı 100/set alt kümesi (yeniden-üretim denetimi); sağlık bandı (şans+0.05 ortalaması / KIRMIZI). Kesin denetim valrep_uyum = 1.0"},
                               ] + [{"tur": "aralik", "varyant": f"H05_prompt_v{v}-test", "alt": 0.404, "ust": 0.95, "kaynak": "aynı (50/set alt küme)"} for v in (2, 3, 4, 5)]
                  + a3},
        },
        "_olusturma": datetime.now().isoformat(timespec="seconds"),
    }


if __name__ == "__main__":
    main()
