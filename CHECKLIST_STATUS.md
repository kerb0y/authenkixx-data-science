# Disclaimer and Checklist Status - Phase 1 (not final)

By kerb0y. Team A26-CS200, Asah 2026 capstone, UMKM Authenkixx.

## Final target

The final version of this project is intended to match the team's
Authenkixx use-case document and to fulfil all Main Quest checklist
items for every learning path: Full-Stack (Front End and Back End),
Gen AI, and Data Science.

Use-case core that must stay true in the final version:
- Centralized inventory for multichannel sales, one master record
  (product name, price, stock quantity, availability).
- Main user is the shop owner only.
- Shopee, Tokopedia, and Carousell appear only as manual
  channel labels. There is no automatic two-way sync to those platforms.
- No orders, payments, shipping, promotions, or customer data.

## Current status: Phase 1, not final

This commit is Phase 1. It does NOT yet claim full checklist
compliance. Do not quote Phase 1 numbers or features as the final
result.

### Fulfilled in Phase 1

- Full-Stack: decoupled Express backend and Vite frontend, routes
  under /api/v1/, Joi validation, Axios networking, clear
  success/failure/loading states, Gen AI accessed only via the
  backend, Gen AI history stored, API contract agreed across repos,
  GitHub history for all three repos.
- Full-Stack + Data Science integration: GET /api/v1/insights now
  serves Data Science business summary and baseline model metrics,
  with a graceful fallback when those files are missing.
- Gen AI: problem explained in README, preprocessing before the
  model, 4-intent classifier, comparison of 3 models/configurations
  with the same metrics and a selection reason in README, structured
  prompts, out-of-context refusal tested (24/24 refused, 12/12
  in-scope not refused in Phase 1), invalid-input and service-failure
  handling, Swagger/OpenAPI docs.
- Data Science: data wrangling, business questions, findings and
  recommendations, data dictionary, labelled dummy dataset,
  train/test split with no leakage for the baseline model, interactive
  Streamlit dashboard with filters and file upload, outputs provided
  in a form other teams can consume.
- Data Science: regression/forecasting model plus multi-model
  comparison (2 Desember 2026, verified by running
  `analysis/forecast_model.py` on the Nike dummy dataset):
  7-day unit forecast per product with a time-based split, 3 learned
  models plus 1 naive baseline compared on the same test set with
  MAE/RMSE/R2, results in `outputs/forecast_model.json`, forecast
  table shown in the Streamlit dashboard. Honest scope: this
  fulfils the checklist item as a pipeline demo on dummy data only.
  The old classification baseline is unchanged in meaning:
  accuracy 0.8333 equals guessing that no product is low on stock,
  macro F1 0.4545. The best forecast model (HistGradientBoosting, test MAE 3.625)
  beats the naive baseline (test MAE 4.5142) but only modestly,
  because the dummy series is noisy and stock was generated
  independently of sales. Neither model is a production restock
  recommendation; both must be retrained and re-compared on
  owner-decided real data.

### Partial in Phase 1

- Tailwind CSS is loaded via CDN in the prototype; a proper install
  is still needed for production.
- Prototype persistence is a JSON file, not a production database.
- Gen AI history is stored in a JSON file, not a database.
- Data Science outputs are served as JSON through /api/v1/insights,
  but the Streamlit dashboard itself is not yet embedded in the
  Full-Stack web app. (The dashboard now shows the 7-day forecast
  from `outputs/forecast_model.json`; the new forecast file itself
  is not yet wired into `/api/v1/insights`, that wiring is still
  open for the Full-Stack repo.)
- The Gen AI intent model is trained on dummy intent examples, not
  yet on data supplied by the Data Science team in the checklist sense.
- The generative AI code path exists but is disabled without an API
  key, so no proprietary generative call has been demonstrated yet.

### Not yet built

- Public deployment to a free tier (frontend, backend, production
  database). Phase 1 runs locally only.
- Real embedding model plus vector database RAG (ChromaDB, FAISS,
  Pinecone, or Weaviate). Phase 1 uses TF-IDF retrieval only.
- Login or multi-user authentication. Phase 1 is owner-only and
  single-user by design.
- Optional side quests, if the team chooses them: sentiment
  classification model, and Telegram/WhatsApp integration.
- Replacement of dummy data with owner-decided data, and retraining
  plus re-comparison of models on that larger data.

## Side Quest (dinilai 3 Des 2026 dari Checklist Tech Stack yang dikirim Ade)

- D1 dashboard Streamlit interaktif: terpenuhi (`dashboard/app.py`).
- D2 indikator bisnis + filter: terpenuhi (metric total unit/revenue, multiselect channel/produk, bar chart).
- D3 update data lewat unggahan: terpenuhi (`st.file_uploader`).
- D4 data primer: terpenuhi sebagai dummy berlabel (data primer UMKM tidak tersedia; dummy sesuai karakteristik, dilabeli contoh).
- D5 dasbor terintegrasi ke aplikasi web: terpenuhi lewat `GET /api/v1/insights` (bagian Dashboard Data Science + tabel forecast 7 hari tampil di frontend); aplikasi Streamlit sendiri tidak di-embed di aplikasi web.
- D6 kebutuhan data disepakati dengan Gen AI: terpenuhi (katalog Nike dummy yang sama, 120 produk).
- D7 pelabelan/transformasi/feature engineering: terpenuhi (lag1, lag7, mean7/14/30, std7, trend7, day-of-week, harga, kategori).
- D8 data dictionary: terpenuhi (`data/data_dictionary.md`).
- D9 train/test tanpa leakage: terpenuhi (stratified untuk baseline; time-based split untuk forecast, fitur hanya dari histori).
- D10 classification/regression/forecasting: terpenuhi (baseline klasifikasi + forecast Ridge + 3 model + naive baseline). Kekurangan yang ditemukan saat audit 3 Des 2026: baseline klasifikasi TIDAK bisa diperbaiki, karena ketiga fiturnya tidak punya sinyal soal stok menipis (korelasi 0.13/0.06/0.17; stok dummy dibuat independen dari penjualan). Percobaan di split yang sama (LogReg class_weight=balanced macro F1 0.4667, RandomForest 0.5819) tidak cukup untuk disebut perbaikan yang jujur di test set sekecil ini (24 baris, 4 positif). Model dibiarkan apa adanya dan keterbatasannya ditulis lengkap di `baseline_model.json` dan README bagian baseline; sinyal stok menipis yang dipakai prototipe adalah aturan stok <= 5 di forecast dan dashboard, bukan classifier ini.
- Perbaikan 3 Des 2026 (audit kekurangan): `API_CONTRACT.md` di ketiga repo sudah beda isinya (salinan DS masih menulis forecast "belum di-wire" ke insights, padahal sudah ter-wire sejak Phase 2). Disatukan ke satu versi yang sama persis di ketiga repo. File `.dockerignore` juga ditambahkan (sebelumnya tidak ada; build context Docker ikut mengirim .venv dan file tes).
- D11 evaluasi pengaruh feature engineering: terpenuhi 3 Des 2026 (dibangun Musa, karena Ade memutuskan paket tugas tim tidak dipakai dan semua dikerjakan Musa). Ablasi di `analysis/feature_ablation.py`: Ridge yang sama, fitur lengkap (13 fitur) MAE 3.6317 vs hanya lag (lag1, lag7) MAE 4.533, selisih 0.9013; hasil di `outputs/feature_ablation.json`. Batasan: satu model dan satu split, data dummy.
- D12 uji data tak terlihat: terpenuhi.
- D13 bandingkan model + keterbatasan: terpenuhi (`forecast_model.json` dan `baseline_model.json` mencantumkan limitation).
- D14 prediksi terintegrasi ke aplikasi web: terpenuhi (tabel forecast di frontend lewat insights).

## Data warning

All figures are dummy, labelled dummy. Since the Nike dummy
update, inventory and Data Science use the SAME product set:
120 Nike dummy products (NK-DUMMY-001 to NK-DUMMY-120) and
86,400 dummy sales rows (2026-01-01 to 2026-06-29). The old
Phase 1 mismatch (6-product inventory vs 600-row September 2026
summary) no longer applies to the current outputs; do not mix
old and new figures in one summary.
