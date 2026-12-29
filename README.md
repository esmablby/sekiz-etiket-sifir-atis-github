# Sekiz Etiket mi, Sıfır mı?

SetFit (sınıf başına 8 etiket) ile kalibre sıfır-atış dil modelinin (Qwen2.5-1.5B-Instruct) ön-kayıtlı karşılaştırması. Görevler: SST-2, CR, TREC-6, AG News.

**Yazarlar:** Esmanur Balıbey, Ufuk Asıl (Ostim Teknik Üniversitesi)

## İçerik

| Klasör | İçerik |
|---|---|
| `scripts/` | Veri hazırlama, SetFit ve sıfır-atış koşum betikleri |
| `varyantlar/` | Hipotez varyantları, test (K5) ve revizyon analizleri |
| `hipotezler/` | Ön-kayıt kartları |
| `runs/`, `sonuclar/` | Ham koşum kayıtları, tahminler ve sonuç tabloları |
| `onbellek/` | LLM skor önbellekleri |
| `kanit/` | Makaledeki sayıların kanıt defteri |
| `data/` | Veri bildirimi ve alt küme indisleri (metin verisi dahil değil) |
| `env/` | Kurulum notları ve sabitlenmiş paket sürümleri |
| `kuyruk/`, `gunluk/` | Koşum kuyrukları ve deney günlüğü |

## Kurulum

Python 3.11 kullanıldı; tüm koşumlar CPU üzerindedir. Ayrıntı: `env/KURULUM.md`.

```powershell
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install -r env/requirements.lock
```

Betikler modelleri sabit revizyondan ve **çevrimdışı** yükler; modeller önceden indirilmelidir (revizyonlar `env/KURULUM.md` içinde). Veri kümeleri depoda yoktur, `scripts/veri_hazirla.py` ile yeniden üretilir.

## Ana adımlar

`<k>` seed numarasıdır; çıktı dizini argümanları kısaltılmıştır.

```powershell
python scripts/veri_hazirla.py --kontrol
python scripts/rakip_kos.py --seed <k> --setler sst2,cr,trec,agnews --split val
python scripts/llm_zeroshot.py --seed 0 --split val --dtype float32
python varyantlar/H01_llm_kalib/kalibre.py --alt-kume <k> --seed <k>
python varyantlar/K5_test/sf_test_kos.py --mod setfit --seed <k> --varyant baseline_setfit-test --test-etiket 1
python varyantlar/K5_test/llm_test_skor.py --kol llm1 --varyant baseline_llm0-test --test-etiket 1
python varyantlar/K5_test/k5_analiz.py
```

Son adım, test karşılaştırmalarını diskteki tahminlerden model çağırmadan yeniden üretir.

`varyantlar/K5_test/kuyruk_kur.py`, bu depoda bulunmayan bir yerel koşum kuyruğu aracını çağırır; sonuçları yeniden üretmek için gerekli değildir.

## Lisans

Bu depo MIT lisansı altındadır (`LICENSE` dosyası). Kullanılan açık kaynak bileşenler kendi lisanslarına tabidir (ör. SetFit, Apache-2.0).
