# Ortam Kurulumu — Konu 1.9 (hedef B: bu makine, CPU)

Kuruldu: 2026-10-18 · Rapor: `env/ortam-yerel.md` (rc=10: torch var, GPU yok)

## Donanım
- CPU: Intel Core i7-1165G7 @ 2.80GHz, 4 çekirdek / 8 iş parçacığı (dizüstü)
- GPU: Intel Iris Xe (bütünleşik) — PyTorch tarafından kullanılmaz; tüm koşumlar CPU
- RAM 31.7 GB · Windows 11 Pro AMD64

## Neden ortam OneDrive DIŞINDA
Workspace OneDrive altında ve yolu uzun. İlk venv denemesi `transformers` içinde Windows MAX_PATH (260)
sınırına takıldı (`FileNotFoundError ... configuration_audio_spectrogram_transformer.py`). Ayrıca GB'lık
paket/model dosyalarının OneDrive senkronuna girmesi istenmez. Bu yüzden:
- **venv:** `%LOCALAPPDATA%\dz\1-9\.venv` (= `<HOME>\AppData\Local\dz\1-9\.venv`)
- **HF önbelleği (modeller + ham veri):** `%LOCALAPPDATA%\dz\1-9\hf_cache` (`HF_HOME`)
- İşlenmiş veri dosyaları ve tüm koşum çıktıları (`runs/`, `sonuclar/` …) workspace içinde kalır.

## Sıfırdan kurulum (kopyala-çalıştır, PowerShell)
```powershell
python -m pip install --user uv
$root = "$env:LOCALAPPDATA\dz\1-9"
New-Item -ItemType Directory -Force $root
python -m uv venv "$root\.venv" -p 3.11 --python-preference managed
$py = "$root\.venv\Scripts\python.exe"
python -m uv pip install --python $py torch --index-url https://download.pytorch.org/whl/cpu
python -m uv pip install --python $py -r env\requirements.lock   # pinli sürümler
```

## Her koşumda ortam değişkenleri
```powershell
$env:HF_HOME = "$env:LOCALAPPDATA\dz\1-9\hf_cache"
$env:PYTHONIOENCODING = "utf-8"
$env:TOKENIZERS_PARALLELISM = "false"
$PY = "$env:LOCALAPPDATA\dz\1-9\.venv\Scripts\python.exe"
```
Workspace betikleri (`kosum.py`, `kuyruk.py`, `scripts/*.py`) bu `$PY` ile çağrılır; sistem Python 3.13 KULLANILMAZ.

## Doğrulama çıktısı
```
torch 2.14.1+cpu · cuda.is_available() = False · get_num_threads() = 4
setfit 1.2.0 · transformers 5.20.1 · sentence-transformers 6.1.0
from setfit import SetFitModel, Trainer, TrainingArguments → ok
```
Python 3.11.17 (uv-managed). Tam pin listesi: `env/requirements.lock` (66 paket).

## Önceden indirilen modeller (HF_HOME, 2026-10-18; toplam ~3.4 GB)
| Model | Rol | HF commit |
|---|---|---|
| sentence-transformers/paraphrase-mpnet-base-v2 | SetFit gövdesi (makaledeki varsayılan) | 6cc9279c672dc57f94445ef259b28a1b736fec8f |
| Qwen/Qwen2.5-1.5B-Instruct | sıfır-atış LLM | 989aa7980e4cf806f80c7fef2b1adb7bc71aa306 |
Windows'ta HF önbelleği symlink'siz (Developer Mode kapalı) çalışır — yalnız disk kullanımı artar, sonuç etkilenmez.
İndirme sırasında geçici ağ kopmaları (RemoteProtocolError, WinError 10054) görüldü; yeniden deneme ile tamamlandı.

## Notlar
- Python 3.11 venv'de `pip` yok; paket eklemek için `python -m uv pip install --python $PY <paket>`
  ve ardından `python -m uv pip freeze --python $PY > env\requirements.lock`.
- Uzun koşumlarda dizüstü **şarja takılı**, güç modu "en iyi performans", uyku kapalı olmalı.
