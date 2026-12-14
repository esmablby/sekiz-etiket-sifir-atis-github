# Veri Manifesti — SST-2, CR, TREC (6 kaba sınıf), AG News (Konu 1.9 / nlp-9)

> Bu dosya `scripts/veri_hazirla.py` tarafından OTOMATİK üretilir; elle düzenlemeyin. Tüm sayılar betiğin çalıştırılmasından ölçülmüştür.

İndirme/hazırlama komutu: `$env:HF_HOME="$env:LOCALAPPDATA\dz\1-9\hf_cache"; $env:PYTHONIOENCODING="utf-8"; & "$env:LOCALAPPDATA\dz\1-9\.venv\Scripts\python.exe" -I scripts\veri_hazirla.py`  
Yeniden-üretim kontrolü: `& "$env:LOCALAPPDATA\dz\1-9\.venv\Scripts\python.exe" -I scripts\veri_hazirla.py --kontrol`  
Tarih (UTC): 2026-10-17 21:46:02 · Hedef makine: <HOST> (Windows 10, AMD64) · Ortam: Python 3.11.17 (`<HOME>\AppData\Local\dz\1-9\.venv\Scripts\python.exe`), huggingface_hub 1.33.0 · HF_HOME=`<HOME>\AppData\Local\dz\1-9\hf_cache`  
Betik sha256: `10244dea7378f3e40cf6c5a337cf778c0fa714c9b50f6e219d9e968a8a9f7486`

## Kaynak seçimi ve gerekçe
- SetFit makalesinin (Tunstall vd. 2022) kullandığı SetFit hub sürümleri seçildi: aynı metin ön-işlemesi (tokenize edilmiş SentEval biçimi) ve aynı resmî test kümeleri → SetFit literatürüyle doğrudan karşılaştırılabilirlik. Hepsi düz JSONL; `hf_hub_download` ile **sabit commit**'te indirilir (script tabanlı yükleyici yok, `datasets` sürümünden bağımsız).
- SST-2: `SetFit/sst2` (cümle düzeyi, etiketli test=1821). GLUE `stanfordnlp/sst2` test etiketsiz olduğundan seçilmedi. Resmî dev (872) **hiçbir yerde kullanılmaz** (yalnız sızıntı raporu); seçim kümesi train'den ayrılır (alan-protokolleri §01, sözleşme V4).
- CR: `SetFit/SentEval-CR` (resmî bölme yok; kart: test = rastgele %20).
- TREC: `SetFit/TREC-QC`, etiket = `label_coarse` (6 kaba sınıf), ad = `label_coarse_text`. `trec` (CogComp) yerine seçildi: aynı Li & Roth train/test, düz JSONL, sabitlenebilir commit.
- AG News: `SetFit/ag_news` (= `ag_news` + `label_text` alanı; aynı 120000/7600).

## Protokol parametreleri
- Validation: train'den (test/tekrar temizliği SONRASI) sınıf-tabakalı, **seed=1234**, n = min(500, max(300, round(0.1·N))). Gerekçe: büyük setlerde 500 (seçim gürültüsü ~±2 puan, CPU bütçesine uygun), küçük setlerde (CR) ≈%10 ama ≥300; few-shot havuzu bundan etkilenmez (sınıf başına 8 örnek yeter).
- 8-shot örneklemleri: seed [0, 1, 2, 3, 4], sınıf başına 8, train_pool'dan, SetFit `sample_dataset` mantığı (seed'li karıştır → her sınıftan ilk 8 → seed'li karıştır). Aynı dosyalar TÜM koşumlarda kullanılır. Not: setfit/pandas RNG'si kullanılmadığından setfit'in kendi örnekleriyle birebir aynı değildir (mantık aynı).
- unlabeled_2000: train_pool − (5 few-shot örneklemin birleşimi) içinden seed=1234, 2000 örnek; `label=-1`. Gerçek etiketler `unlabeled_2000_gold.jsonl`'da (yalnız pseudo-label doğruluğu ölçümü için; eğitimde KULLANILMAZ).
- TEST KİLİTLİ: `data/<set>/test.jsonl` yalnız yazıldı ve istatistiği alındı; döngü boyunca kullanılmaz.

## sst2 — `SetFit/sst2` @ `00ea8ccb7a54b4e3780a3e51aa3f80361ff849c0`
Hub HEAD (indirme anı): `00ea8ccb7a54b4e3780a3e51aa3f80361ff849c0` (sabit commit ile aynı)

### Bütünlük (ham dosyalar)
| bölüm | dosya | satır | HF datasets-server satır | bayt (ölçülen / resmî) | sha256 ölçülen | resmî LFS sha256 eşleşme |
|---|---|---|---|---|---|---|
| train | train.jsonl | 6920 | 6920 | 1071431 / 1071431 | `7a4b1cfdd65be1dc48339404db86528bb2427e1d8772860ef838b76b8c38c4a8` | EVET |
| dev | dev.jsonl | 872 | 872 | 136292 / 136292 | `573c3ed18d96aa0a79a6e5980a544b80543317a319f18bd4f1660c16b2f6b939` | EVET |
| test | test.jsonl | 1821 | 1821 | 281037 / 281037 | `08c1dbec23b2a6f5752158463da7e31b4376cb51997ef63a95abd75f0a29f67e` | EVET |

### Split ve üretilen dosyalar
| dosya | satır | sha256 | kaynak |
|---|---|---|---|
| labels.json | — | `723d5ef3b42a4c8a588d6b61618803813ecb70925f7aa424e618a29e107263ef` | int → ad |
| test.jsonl | 1821 | `3a6a254b8260deae1f82cc2ba31e060b22c0e5b372a44012732bb5c30e5729b4` | resmî test (kilitli) |
| val.jsonl | 500 | `1f5b9ac7424557f045364df7c6eed3104fc9de244a3c48c9c09367c7d8b6bdcb` | temiz train'den tabakalı seed=1234 |
| train_pool.jsonl | 6409 | `26ec39995b104c094e4062b4b9f3b4d39c387a6a03c55779895f73c1bd4576b0` | temiz train − val |
| unlabeled_2000.jsonl | 2000 | `c270953ce9e8e25fa4fcc116a21f61ce2550a78188531f70a1afdff8610a8cc9` | train_pool − fewshot birleşimi, seed=1234, label=-1 |
| unlabeled_2000_gold.jsonl | 2000 | `e8f796833e1436f00b1101e820c0799ff6d2dcc1c256a6758acc7869410d769f` | unlabeled_2000'in gerçek etiketleri (yalnız analiz) |
| fewshot_8_seed0.jsonl | 16 | `21aedd52bae4250ca357f2a6d2248a4893a00fcd5726b456f730034970a8a9c8` | train_pool, SetFit sample_dataset mantığı |
| fewshot_8_seed1.jsonl | 16 | `4b12170b87a763445cc2b4f1236be81784aa33b3bf60f15454f515d1b9eda966` | train_pool, SetFit sample_dataset mantığı |
| fewshot_8_seed2.jsonl | 16 | `c3fe00a1568ad7d7fc74322f72431725501769ee292dc191cb7c429fb813aec6` | train_pool, SetFit sample_dataset mantığı |
| fewshot_8_seed3.jsonl | 16 | `80cc3b273e43632392bcfccb33be117fad902fd47a1eef77310ca018ccd52f73` | train_pool, SetFit sample_dataset mantığı |
| fewshot_8_seed4.jsonl | 16 | `59487d64df3c329d6e0a6b2c82aa3e52eb33512f14acf15b89c66761ae4e34a3` | train_pool, SetFit sample_dataset mantığı |

Temiz train = 6909 · val = 500 (min(500, max(300, round(0.1*N_temiz_train))), tabakali, seed=1234) · few-shot birleşimi (5 seed, benzersiz) = 80

### Sınıf dağılımı
Etiketler: 0: negative | 1: positive

| bölüm | 0 | 1 | maks/min |
|---|---|---|---|
| test | 912 | 909 | 1.003 |
| val | 239 | 261 | 1.092 |
| train_pool | 3065 | 3344 | 1.091 |
| unlabeled_2000_gold | 967 | 1033 | 1.068 |
| fewshot_8_seed0 | 8 | 8 | 1.0 |
| fewshot_8_seed1 | 8 | 8 | 1.0 |
| fewshot_8_seed2 | 8 | 8 | 1.0 |
| fewshot_8_seed3 | 8 | 8 | 1.0 |
| fewshot_8_seed4 | 8 | 8 | 1.0 |

### Sızıntı denetimi (normalize metin: lower+strip)
- Ham train ∩ test: **3** örnek (2 benzersiz metin) → train tarafından çıkarıldı.
- Train-içi tekrar çıkarılan: 8 · etiket çatışmalı grup: 0 (0 örnek, tamamen çıkarıldı) · boş metin: 0
- Test-içi tekrar (değiştirilmedi, yalnız rapor): 0
- Son durum (çakışan örnek sayısı): train_pool∩test: 0 · val∩test: 0 · train_pool∩val: 0 · fewshot_birlesim∩test: 0 · fewshot_birlesim∩val: 0 · unlabeled∩test: 0 · unlabeled∩val: 0 · unlabeled∩fewshot_birlesim: 0 · fewshot_birlesim⊂train_pool (beklenen=birlesim boyutu): 80
- SST-2 resmî dev (872 satır, KULLANILMADI): dev∩test 0 · dev∩train_pool 0 · dev∩val 0

### Lisans ve etik
- HF kartlari (SetFit/sst2, stanfordnlp/sst2): lisans 'unknown'. Kaynak: Stanford Sentiment Treebank (Socher vd. 2013, EMNLP). Ticari kullanim icin acik lisans yok; akademik arastirma kullanimi + atif.
- Atıf: Socher vd. 2013, Recursive Deep Models for Semantic Compositionality Over a Sentiment Treebank, EMNLP.

### Literatürle uyum
- Literatür test = 1821 · ölçülen = 1821 → UYUMLU. SST-2 cumle duzeyi (SentEval/SST) test=1821; GLUE SST-2 dev=872 (GLUE test etiketsiz). SetFit makalesinde SST-2 'gelistirme' setidir.

## cr — `SetFit/SentEval-CR` @ `c9ccf96a8fea3c88f5573b8a11228e0122a3c7cc`
Hub HEAD (indirme anı): `c9ccf96a8fea3c88f5573b8a11228e0122a3c7cc` (sabit commit ile aynı)

### Bütünlük (ham dosyalar)
| bölüm | dosya | satır | HF datasets-server satır | bayt (ölçülen / resmî) | sha256 ölçülen | resmî LFS sha256 eşleşme |
|---|---|---|---|---|---|---|
| train | train.jsonl | 3012 | 3012 | 427067 / None | `b68583b287b40f1a267c8284c2b3e8e6e43d55939ab449efe31a3934410d298e` | resmî hash yok (LFS değil) |
| test | test.jsonl | 753 | 753 | 109117 / None | `d0741326fedcaf98e3ef615202292c4d4b46b8056a1c256339dc5281ac7bf94a` | resmî hash yok (LFS değil) |

### Split ve üretilen dosyalar
| dosya | satır | sha256 | kaynak |
|---|---|---|---|
| labels.json | — | `723d5ef3b42a4c8a588d6b61618803813ecb70925f7aa424e618a29e107263ef` | int → ad |
| test.jsonl | 753 | `9ca4a6efe084cdca564effc332a2c4f6efd471c0c9351fafea51f8077f92d112` | resmî test (kilitli) |
| val.jsonl | 301 | `64671a2587e2296eb32b4f9dfe87f52bd6fc115eb9555e085279ffa10dc95a95` | temiz train'den tabakalı seed=1234 |
| train_pool.jsonl | 2711 | `a7cb1f9ec5f3baa791e909130fa0b8facaa32970b8f70c8ef3b71d94dca12f66` | temiz train − val |
| unlabeled_2000.jsonl | 2000 | `17ebb343484d18ed318f62d7ea91fb229af344e3e9ff24cf1777bae7516fc317` | train_pool − fewshot birleşimi, seed=1234, label=-1 |
| unlabeled_2000_gold.jsonl | 2000 | `4ce5e632fdb9b9214ddf8d00c37a47a992b0dbee30cfcb82f2289f6010a50f21` | unlabeled_2000'in gerçek etiketleri (yalnız analiz) |
| fewshot_8_seed0.jsonl | 16 | `3a3472851eed80de25ce601f8417767b3939d2f006ef8a71f9de3168ef41d456` | train_pool, SetFit sample_dataset mantığı |
| fewshot_8_seed1.jsonl | 16 | `489d574f864c54467cde3f5df13b69db5492247a286eed796424db7a19057433` | train_pool, SetFit sample_dataset mantığı |
| fewshot_8_seed2.jsonl | 16 | `de1fdb9beb80d6c0d89a655c5d4abec82a588b10ec2da7776c2dad79bf5b68d7` | train_pool, SetFit sample_dataset mantığı |
| fewshot_8_seed3.jsonl | 16 | `5712ece3e1d53f8b0684c27644614226c3c549bd08069b1eadd3938b50898473` | train_pool, SetFit sample_dataset mantığı |
| fewshot_8_seed4.jsonl | 16 | `fd4ed622b4540c36fe3458a126e8eaa51062c05295059dee850cbe7619a237f7` | train_pool, SetFit sample_dataset mantığı |

Temiz train = 3012 · val = 301 (min(500, max(300, round(0.1*N_temiz_train))), tabakali, seed=1234) · few-shot birleşimi (5 seed, benzersiz) = 80

### Sınıf dağılımı
Etiketler: 0: negative | 1: positive

| bölüm | 0 | 1 | maks/min |
|---|---|---|---|
| test | 286 | 467 | 1.633 |
| val | 108 | 193 | 1.787 |
| train_pool | 971 | 1740 | 1.792 |
| unlabeled_2000_gold | 706 | 1294 | 1.833 |
| fewshot_8_seed0 | 8 | 8 | 1.0 |
| fewshot_8_seed1 | 8 | 8 | 1.0 |
| fewshot_8_seed2 | 8 | 8 | 1.0 |
| fewshot_8_seed3 | 8 | 8 | 1.0 |
| fewshot_8_seed4 | 8 | 8 | 1.0 |

### Sızıntı denetimi (normalize metin: lower+strip)
- Ham train ∩ test: **0** örnek (0 benzersiz metin) → train tarafından çıkarıldı.
- Train-içi tekrar çıkarılan: 0 · etiket çatışmalı grup: 0 (0 örnek, tamamen çıkarıldı) · boş metin: 0
- Test-içi tekrar (değiştirilmedi, yalnız rapor): 0
- Son durum (çakışan örnek sayısı): train_pool∩test: 0 · val∩test: 0 · train_pool∩val: 0 · fewshot_birlesim∩test: 0 · fewshot_birlesim∩val: 0 · unlabeled∩test: 0 · unlabeled∩val: 0 · unlabeled∩fewshot_birlesim: 0 · fewshot_birlesim⊂train_pool (beklenen=birlesim boyutu): 80

### Lisans ve etik
- HF karti (SetFit/SentEval-CR): lisans alani yok. Kaynak: Customer Reviews (Hu & Liu 2004, KDD). Acik lisans yok; akademik arastirma + atif.
- Atıf: Hu & Liu 2004, Mining and Summarizing Customer Reviews, KDD.

### Literatürle uyum
- Resmî literatür test boyutu yok. Ölçülen test = 753. CR'nin resmi train/test bolmesi YOK (SentEval 10-kat CV kullanir). SetFit/SentEval-CR kartina gore test = orijinal verinin rastgele %20'si (HF datasets-server: 753).

## trec — `SetFit/TREC-QC` @ `0a34640b3cac3affef6f0abdfb81e3d0ecffcf92`
Hub HEAD (indirme anı): `0a34640b3cac3affef6f0abdfb81e3d0ecffcf92` (sabit commit ile aynı)

### Bütünlük (ham dosyalar)
| bölüm | dosya | satır | HF datasets-server satır | bayt (ölçülen / resmî) | sha256 ölçülen | resmî LFS sha256 eşleşme |
|---|---|---|---|---|---|---|
| train | train.jsonl | 5452 | 5452 | 1272405 / 1272405 | `2ccf359da160a8e461c4d85cc4b20aafe5defc3175489fc4f93e9ede20f0f215` | EVET |
| test | test.jsonl | 500 | 500 | 109385 / 109385 | `fafc3f4576ccfb08a8d8e95a3a93041ebf61deaa8a020e26963617f171bdc6e6` | EVET |

### Split ve üretilen dosyalar
| dosya | satır | sha256 | kaynak |
|---|---|---|---|
| labels.json | — | `652ea036f91076978b4c692e753e821b0e78aeb7eb2d34ed3d11be14aa1ca0b0` | int → ad |
| test.jsonl | 500 | `11b9d3eb17c825bbe399484169983e7e9b10690805ad11efbe0834eadda6718e` | resmî test (kilitli) |
| val.jsonl | 500 | `4b440cb87cf2ab16d87d7e2d3cdaaf8ae6529dccccd32222efb95f74c972a472` | temiz train'den tabakalı seed=1234 |
| train_pool.jsonl | 4869 | `0336adf332a6db926d60da8b29de49620f54d5206e1125cdcc423eb3c2278cb7` | temiz train − val |
| unlabeled_2000.jsonl | 2000 | `2816c25529fddc77782ab4b2898fa3b331476da5a8fbbe3c2e4a7383cbc389d2` | train_pool − fewshot birleşimi, seed=1234, label=-1 |
| unlabeled_2000_gold.jsonl | 2000 | `66a40ec52dc25736b6bb0239544a3db387cd1b84a2201c136ffeacbe752db934` | unlabeled_2000'in gerçek etiketleri (yalnız analiz) |
| fewshot_8_seed0.jsonl | 48 | `82a0d7f78dcc59f3139063fe858212d1846adf0bc26f9073e530fc1facc49642` | train_pool, SetFit sample_dataset mantığı |
| fewshot_8_seed1.jsonl | 48 | `6e7855e4bed3c289482c248729b175fcea0600c11a67a8197e6ce6609a9aa35a` | train_pool, SetFit sample_dataset mantığı |
| fewshot_8_seed2.jsonl | 48 | `b80252fd9a7bd0254266d88fa2acc7a873339eff6b1463848593b6533e6d0d98` | train_pool, SetFit sample_dataset mantığı |
| fewshot_8_seed3.jsonl | 48 | `0d890cb751b34f314dced56b5b20823f9f8b3d1a2e8f462126bf76fb6ff963f7` | train_pool, SetFit sample_dataset mantığı |
| fewshot_8_seed4.jsonl | 48 | `124d10ed650d488701b57a91afdae400471b6c8e5c9b1c0582effa9dadadf14e` | train_pool, SetFit sample_dataset mantığı |

Temiz train = 5369 · val = 500 (min(500, max(300, round(0.1*N_temiz_train))), tabakali, seed=1234) · few-shot birleşimi (5 seed, benzersiz) = 228

### Sınıf dağılımı
Etiketler: 0: description and abstract concepts (DESC) | 1: entities (ENTY) | 2: abbreviation (ABBR) | 3: human beings (HUM) | 4: numeric values (NUM) | 5: locations (LOC)

| bölüm | 0 | 1 | 2 | 3 | 4 | 5 | maks/min |
|---|---|---|---|---|---|---|---|
| test | 138 | 94 | 9 | 65 | 113 | 81 | 15.333 |
| val | 107 | 116 | 8 | 113 | 80 | 76 | 14.5 |
| train_pool | 1039 | 1129 | 76 | 1102 | 776 | 747 | 14.855 |
| unlabeled_2000_gold | 434 | 456 | 19 | 459 | 332 | 300 | 24.158 |
| fewshot_8_seed0 | 8 | 8 | 8 | 8 | 8 | 8 | 1.0 |
| fewshot_8_seed1 | 8 | 8 | 8 | 8 | 8 | 8 | 1.0 |
| fewshot_8_seed2 | 8 | 8 | 8 | 8 | 8 | 8 | 1.0 |
| fewshot_8_seed3 | 8 | 8 | 8 | 8 | 8 | 8 | 1.0 |
| fewshot_8_seed4 | 8 | 8 | 8 | 8 | 8 | 8 | 1.0 |

### Sızıntı denetimi (normalize metin: lower+strip)
- Ham train ∩ test: **11** örnek (11 benzersiz metin) → train tarafından çıkarıldı.
- Train-içi tekrar çıkarılan: 72 · etiket çatışmalı grup: 0 (0 örnek, tamamen çıkarıldı) · boş metin: 0
- Test-içi tekrar (değiştirilmedi, yalnız rapor): 0
- Son durum (çakışan örnek sayısı): train_pool∩test: 0 · val∩test: 0 · train_pool∩val: 0 · fewshot_birlesim∩test: 0 · fewshot_birlesim∩val: 0 · unlabeled∩test: 0 · unlabeled∩val: 0 · unlabeled∩fewshot_birlesim: 0 · fewshot_birlesim⊂train_pool (beklenen=birlesim boyutu): 228

### Lisans ve etik
- HF kartlari (SetFit/TREC-QC lisans alani yok; CogComp/trec: 'unknown'). Kaynak: Li & Roth 2002 (COLING), UIUC CogComp. Acik lisans yok; akademik + atif.
- Atıf: Li & Roth 2002, Learning Question Classifiers, COLING.

### Literatürle uyum
- Literatür test = 500 · ölçülen = 500 → UYUMLU. Li & Roth 2002: train 5452 (train_5500.label), test 500 (TREC_10).

## agnews — `SetFit/ag_news` @ `ca5ba619eb034211db5f70932b6702efd21e7c73`
Hub HEAD (indirme anı): `ca5ba619eb034211db5f70932b6702efd21e7c73` (sabit commit ile aynı)

### Bütünlük (ham dosyalar)
| bölüm | dosya | satır | HF datasets-server satır | bayt (ölçülen / resmî) | sha256 ölçülen | resmî LFS sha256 eşleşme |
|---|---|---|---|---|---|---|
| train | train.jsonl | 120000 | 120000 | 33838305 / 33838305 | `ea432c816ef5219d8bd1e049d63f5e05ad76b35e5efd15420d48a96f15ddaa94` | EVET |
| test | test.jsonl | 7600 | 7600 | 2133843 / 2133843 | `68290dee715edcb5a28ff1f3fc933ea7649fb0f01263af94411cfec255c55284` | EVET |

### Split ve üretilen dosyalar
| dosya | satır | sha256 | kaynak |
|---|---|---|---|
| labels.json | — | `21a44d5830e3c8fad963ee7ce040e75ebdd494f14345daf33aece2fa534bc8b8` | int → ad |
| test.jsonl | 7600 | `7f9b0ea43aae8919d9872b5a75cfa28fc58149d512a269a281b8640b52d7d4fa` | resmî test (kilitli) |
| val.jsonl | 500 | `ea9ead6d81b592d9cae71cc0b92498809c977d2a3cbad415a5959bc81f32d69d` | temiz train'den tabakalı seed=1234 |
| train_pool.jsonl | 119379 | `99277b7d40b87953dacf7d446d306054ae50978d80289514ce99f3e4478c80fa` | temiz train − val |
| unlabeled_2000.jsonl | 2000 | `53c3aefe684fdf098d821926991ae5622229fc68b8b5c822d894b7ee0ed1ed9a` | train_pool − fewshot birleşimi, seed=1234, label=-1 |
| unlabeled_2000_gold.jsonl | 2000 | `c829742730dcc0dd5f7b4bab2ec57c57d957230a80f53f0cdf74a7e6a0d74e08` | unlabeled_2000'in gerçek etiketleri (yalnız analiz) |
| fewshot_8_seed0.jsonl | 32 | `26a3cb0cd35a4067347ea7892d7481bc272a94217ec5ae9f690628437c7782eb` | train_pool, SetFit sample_dataset mantığı |
| fewshot_8_seed1.jsonl | 32 | `f4ab6839843e2c79cc14890aaf4bffea509fa0c60f609bb61c2750580be79c2d` | train_pool, SetFit sample_dataset mantığı |
| fewshot_8_seed2.jsonl | 32 | `dee3f82a82a1f1e261e9e2698d6a6e60cd79b9c49fb344397416ae27489d1916` | train_pool, SetFit sample_dataset mantığı |
| fewshot_8_seed3.jsonl | 32 | `0fbe1d87f141047991d5bd67b145509fc33ea90f92f3844462b971d3cd48d530` | train_pool, SetFit sample_dataset mantığı |
| fewshot_8_seed4.jsonl | 32 | `30196e37b93432d1d9a935197fc04ce3b3a64cd57083647007d5cd52d20fee61` | train_pool, SetFit sample_dataset mantığı |

Temiz train = 119879 · val = 500 (min(500, max(300, round(0.1*N_temiz_train))), tabakali, seed=1234) · few-shot birleşimi (5 seed, benzersiz) = 160

### Sınıf dağılımı
Etiketler: 0: World | 1: Sports | 2: Business | 3: Sci/Tech

| bölüm | 0 | 1 | 2 | 3 | maks/min |
|---|---|---|---|---|---|
| test | 1900 | 1900 | 1900 | 1900 | 1.0 |
| val | 125 | 125 | 125 | 125 | 1.0 |
| train_pool | 29866 | 29865 | 29844 | 29804 | 1.002 |
| unlabeled_2000_gold | 512 | 510 | 479 | 499 | 1.069 |
| fewshot_8_seed0 | 8 | 8 | 8 | 8 | 1.0 |
| fewshot_8_seed1 | 8 | 8 | 8 | 8 | 1.0 |
| fewshot_8_seed2 | 8 | 8 | 8 | 8 | 1.0 |
| fewshot_8_seed3 | 8 | 8 | 8 | 8 | 1.0 |
| fewshot_8_seed4 | 8 | 8 | 8 | 8 | 1.0 |

### Sızıntı denetimi (normalize metin: lower+strip)
- Ham train ∩ test: **7** örnek (7 benzersiz metin) → train tarafından çıkarıldı.
- Train-içi tekrar çıkarılan: 86 · etiket çatışmalı grup: 14 (28 örnek, tamamen çıkarıldı) · boş metin: 0
- Test-içi tekrar (değiştirilmedi, yalnız rapor): 0
- Son durum (çakışan örnek sayısı): train_pool∩test: 0 · val∩test: 0 · train_pool∩val: 0 · fewshot_birlesim∩test: 0 · fewshot_birlesim∩val: 0 · unlabeled∩test: 0 · unlabeled∩val: 0 · unlabeled∩fewshot_birlesim: 0 · fewshot_birlesim⊂train_pool (beklenen=birlesim boyutu): 160

### Lisans ve etik
- HF karti (fancyzhx/ag_news): lisans 'unknown'; kart 'akademik topluluk tarafindan arastirma ... ve ticari olmayan her turlu etkinlik' icin saglandigini belirtir -> TICARI KULLANIM KISITLI kabul edilir. Atif: Zhang vd. 2015.
- Atıf: Zhang, Zhao & LeCun 2015, Character-level Convolutional Networks for Text Classification, NeurIPS.

### Literatürle uyum
- Literatür test = 7600 · ölçülen = 7600 → UYUMLU. Zhang vd. 2015: train 120000, test 7600 (sinif basina 30000/1900).

## Belirsizlikler
- Lisanslar: dört setin HF kartında da açık lisans yok ('unknown' / alan yok). Akademik bildiri kullanımı yaygın ve atıfla yapılır; AG News kartı ticari olmayan kullanım ifade eder. Ticari kullanım iddiası yapılmaz.
- SetFit makalesinde SST-2 ve TREC-QC 'geliştirme' setleridir (SetFit hiperparametreleri bunlarda seçilmiş) → bu iki sette SetFit lehine hafif iyimserlik olası; makalede belirtilmeli. SetFit makalesi TREC'i 50 ince sınıfla kullanır; biz 6 kaba sınıf kullanıyoruz (sayılar doğrudan karşılaştırılamaz).
- SetFit makalesi 10 rastgele eğitim bölmesi kullanır; bu çalışma 5 (seed 0–4, konu kartı kısıtı).
- CR'nin resmî test bölmesi yoktur; SetFit/SentEval-CR'nin rastgele %20 testi kullanıldı (başka çalışmaların CR sayıları farklı bölmelere/10-kat CV'ye dayanabilir).
- Sızıntı denetimi yalnız tam normalize metin eşleşmesidir (lower+strip); yakın-kopya (paraphrase, noktalama farkı) tespit edilmez.
- Sıfır-atış LLM (Qwen2.5-1.5B) ön-eğitim verisinde bu kamuya açık test kümelerini görmüş olabilir (veri kontaminasyonu); doğrulanamaz, makalede sınırlılık olarak yazılmalı.
