# Deploy (opsional, disiapkan saja, belum di-deploy)

Dashboard utama untuk MVP disajikan lewat file JSON di `outputs/`
(`forecast_model.json`, `business_summary.json`, `baseline_model.json`)
yang dibaca backend Full-Stack lewat `GET /api/v1/insights`.
Streamlit di repo ini hanya tampilan interaktif tambahan, bukan
satu-satunya jalan.

## Lokal (cara utama)

```bash
python -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python analysis/wrangle_analyze_nike.py
.venv/bin/python analysis/baseline_model_nike.py
.venv/bin/python analysis/forecast_model.py
.venv/bin/streamlit run dashboard/app.py
```

Buka http://localhost:8501. Semua angka adalah data dummy.

## Docker (opsional, belum di-deploy ke mana pun)

```bash
docker build -t authenkixx-data-science .
docker run -p 8501:8501 authenkixx-data-science
```

Image memakai `python:3.12-slim`, menginstal `requirements.txt`,
dan menjalankan `streamlit run dashboard/app.py` di port 8501.
Tidak ada secret, kredensial seller, atau sinkronisasi otomatis
di dalam image ini. Target deploy production (misalnya Railway)
diputuskan nanti oleh tim; file ini hanya menyiapkan opsinya.
