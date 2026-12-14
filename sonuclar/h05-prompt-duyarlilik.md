# H05 — prompt/verbalizer duyarlılığı (rapor kartı) · 5 şablon

Kaynak: v1 = `onbellek/llm0` (U0[:100] önseli ile yeniden kalibre); diğerleri kuyruk `tur2-v2` aşama 3. Seçim yapılmaz; LLM kolunun referansı v1 kalır.

| şablon | run | ham ort | kal ort | sst2 ham/kal | cr ham/kal | trec ham/kal | agnews ham/kal | min kütle |
|---|---|---|---|---|---|---|---|---|
| v1 | `önbellek llm0 (baseline_llm0 / alt1)` | 0.6988 | 0.7902 | 0.778/0.860 | 0.807/0.811 | 0.638/0.644 | 0.572/0.846 | 0.906 |
| v2 | `20261018-213451_H05_prompt_v2_s0` | 0.7469 | 0.8116 | 0.910/0.910 | 0.874/0.821 | 0.738/0.708 | 0.466/0.808 | 0.924 |
| v3 | `20261019-001413_H05_prompt_v3_s0` | 0.7613 | 0.8048 | 0.880/0.912 | 0.897/0.867 | 0.476/0.600 | 0.792/0.840 | 0.069 |
| v4 | `20261019-005627_H05_prompt_v4_s0` | 0.7109 | 0.7775 | 0.750/0.860 | 0.718/0.774 | 0.506/0.612 | 0.870/0.864 | 0.995 |
| v5 | `20261019-015540_H05_prompt_v5_s0` | 0.8351 | 0.8328 | 0.896/0.908 | 0.880/0.877 | 0.686/0.646 | 0.878/0.900 | 0.957 |
| SF (5 seed) | — | 0.8436 | — | 0.874 | 0.887 | 0.766 | 0.847 | — |

## Ön-kayıtlı beklentiler

- **E1** ham val_acc_ort max−min = 13.63 puan (beklenen [3, 15]) → TUTTU; set bazında: sst2 16.0 ✗ [2, 15], cr 17.9 ✗ [2, 15], trec 26.2 ✗ [3, 20], agnews 41.2 ✗ [5, 30]
- **E2** std(kal ort) 1.89 < std(ham ort) 4.80 → TUTTU; set düzeyinde 4/4 (beklenen ≥3). Kalibre max−min: sst2 5.2, cr 10.3, trec 10.8, agnews 9.2
- **E3** SF (0.8436) > LLM-kal ort: 5/5 şablon; set düzeyinde SF > LLM-kal: sst2 2/5, cr 5/5, trec 5/5, agnews 3/5 (beklenen TREC ve CR tam, SST-2/AG'de en az bir dönüş)
- **E4** v3 AG ham TV = 0.122 vs v1 0.362 → TUTTU
- **E5** TREC etiket kütlesi: v1 0.906, v2 0.924, v3 0.069, v4 0.998, v5 0.957
- v1 kalibre sırası: 4/5 (sıra: v5, v2, v3, v1, v4)

## İNCELE / KIRMIZI
- (1) ort > 0.894: yok; (2) set ham max−min > 50: yok; (3) tüm setlerde ham max−min < 1.0: hayır; KIRMIZI tam-FT aşımı: yok

## Sonuç sınıfı (betik): **SET-DUYARLI**
- girdiler: bir şablonda kal ort ≥ SF ort → False; hiçbir set×şablonda dönüş yok → False; kartın SAĞLAM metni (ort + TREC + CR tam) → True (öncelik DUYARLI > SET-DUYARLI > SAĞLAM; E3 notu)

## Ablasyonlar (A1 içerik-serbest önsel, A2 uzunluk-normalize ham)

| şablon | kal (U0[:100]) | A1 içerik-serbest | A2 uzunluk-norm ham |
|---|---|---|---|
| v1 | 0.7902 | 0.7506 | 0.6988 |
| v2 | 0.8116 | 0.7103 | 0.7446 |
| v3 | 0.8048 | 0.7133 | 0.7613 |
| v4 | 0.7775 | 0.8006 | 0.7109 |
| v5 | 0.8328 | 0.7794 | 0.8351 |

## TV mesafesi (ham / kal)

| şablon | sst2 | cr | trec | agnews |
|---|---|---|---|---|
| v1 | 0.222/0.140 | 0.179/0.169 | 0.132/0.164 | 0.362/0.070 |
| v2 | 0.074/0.074 | 0.073/0.133 | 0.070/0.142 | 0.428/0.094 |
| v3 | 0.120/0.088 | 0.050/0.080 | 0.284/0.150 | 0.122/0.084 |
| v4 | 0.250/0.132 | 0.282/0.226 | 0.290/0.170 | 0.066/0.046 |
| v5 | 0.080/0.068 | 0.086/0.090 | 0.110/0.144 | 0.072/0.028 |
