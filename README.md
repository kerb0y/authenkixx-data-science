# Prototype Data Science (Capstone Authenkixx)

Dibuat oleh kerb0y. Semua datanya dummy, tidak ada data asli UMKM,
tidak ada data customer, tidak ada password, dan tidak ada
sinkronisasi otomatis ke platform lain.

## Masalahnya dan peran data

Pemilik toko tidak bisa melihat dalam satu tempat, produk dummy mana
yang laku, kanal mana yang paling laku, atau stok mana yang mulai
menipis. Data menjawab itu dengan mengubah catatan inventory dan
penjualan dummy menjadi total, breakdown per kanal dan produk,
sinyal stok menipis, dan model yang bisa dipakai tim lain dalam
bentuk JSON. Keputusan beneran tetap harus menunggu data asli yang
diputuskan pemiliknya.

## Pertanyaan bisnis (dijawab pakai data dummy)

1. Kanal mana yang menjual unit dummy paling banyak?
2. Produk dummy mana yang paling laku, dan mana yang stoknya menipis?
3. Di hari atau minggu dummy mana stok paling rendah?

## Cara menjalankan

```bash
python -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python analysis/generate_nike_dummy.py     # bikin ulang dataset Nike dummy (seed 42)
.venv/bin/python analysis/wrangle_analyze_nike.py    # -> outputs/business_summary.json
.venv/bin/python analysis/baseline_model_nike.py     # -> outputs/baseline_model.json
.venv/bin/python analysis/forecast_model.py          # -> outputs/forecast_model.json
.venv/bin/python analysis/feature_ablation.py        # -> outputs/feature_ablation.json
.venv/bin/python tests/verify_outputs.py             # cek semua output JSON lawan file dummy
.venv/bin/streamlit run dashboard/app.py             # dashboard interaktif
```

Versi yang terverifikasi jalan: Python 3.12.3, pandas 3.1.2,
scikit-learn 1.9.1, streamlit 1.68.0.

## Data (dummy, sudah dilabeli)

- `data/nike_dummy/nike_products_dummy.csv`: 120 produk Nike dummy
  (Sneakers 48, Running 30, Trail Running 18, Sandal dan Clogs 12,
  Basketball 6, Training 6), harga dummy Rp 513.000 sampai
  Rp 3.440.000, stok dummy 0 sampai 60.
- `data/nike_dummy/nike_sales_dummy.csv`: 64.800 baris, tanggal
  dummy 2026-01-01 sampai 2026-06-29, 120 produk x 3 label kanal
  (Shopee, Tokopedia, Carousell) x 180 hari.
- `data/nike_dummy/nike_data_dictionary.md`: definisi kolom
  lengkap, sumbernya (dibuat oleh
  `analysis/generate_nike_dummy.py`, seed 42), dan batasannya.
  Nilai kanal itu cuma label, bukan bukti penjualan di kanal itu
  dan bukan sinkronisasi.
- Dataset lama `data/dummy_inventory_sales.csv` (600 baris,
  September 2026 dummy, 5 produk) masih ada sebagai arsip, tapi
  bukan lagi sumber output yang dipakai.
- Batasan: stok adalah stok dummy saat ini per produk, bukan
  trayektori stok harian, jadi tidak bisa menghitung stok akhir
  per hari dari file penjualan. Sengaja tidak ada data customer,
  pesanan, pembayaran, atau pengiriman.

## Data wrangling

`analysis/wrangle_analyze_nike.py`: parsing tanggal dummy,
memastikan tidak ada nilai yang hilang, menghitung revenue dummy
(unit x harga dummy), lalu diagregasi per kanal, kategori, dan
produk. Stok menipis dihitung dari stok dummy saat ini per produk
(<= 5), bukan dari stok akhir harian, karena file penjualan tidak
punya trayektori stok.

## Temuan dan rekomendasi (data dummy saja)

- Total unit dummy terjual: 62.518. Total revenue dummy:
  Rp 140.430.805.000 (harga dummy x unit dummy, BUKAN revenue asli,
  dan volumenya sengaja besar buat pemodelan, bukan gambaran toko
  asli).
- Unit per kanal (dummy): Shopee 23.196, Tokopedia 21.562,
  Carousell 17.760. Shopee paling tinggi di dataset dummy ini.
- Unit per kategori (dummy): Sneakers 28.134, Running 16.447,
  Trail Running 7.170, Sandal dan Clogs 5.466, Basketball 3.015,
  Training 2.286.
- Baris penjualan untuk produk stok menipis dummy (stok saat ini
  <= 5): 10.260 dari 64.800 baris.
- Stok dummy saat ini: 120 produk, 101 tersedia, 16 menipis,
  3 habis.

Rekomendasi (cuma sinyal dummy, konfirmasi dulu pakai data asli):
1. Restock produk dummy yang stoknya menipis atau habis sebelum
   makin banyak yang nol.
2. Fokus cek restock ke kanal dan kategori dengan unit dummy
   tertinggi, tapi jangan anggap ranking dummy ini sebagai ranking
   yang asli.
3. Pertahankan satu data induk inventory supaya label kanal tidak
   saling melenceng, dan jangan tambahkan sinkronisasi otomatis di
   prototype ini.

## Model baseline (tanpa leakage)

`analysis/baseline_model_nike.py`: memprediksi apakah sebuah
produk sedang stok menipis (stok dummy saat ini <= 5), dari harga
dummy, total unit dummy terjual 180 hari, dan unit dummy 30 hari
terakhir. Split stratified 80/20, random_state 42 (train 96 baris,
test 24 baris), scaler hanya di-fit di data training, jadi tidak
ada informasi test yang bocor ke training. Modelnya:
LogisticRegression baseline.

Hasil terverifikasi (data dummy): accuracy (test) 0.8333, macro F1
(test) 0.4545, test positive rate 0.1667 (4 dari 24).

Batasan yang jujur: accuracy 0.8333 ini sama dengan sekadar menebak
semua produk tidak menipis (20 dari 24 memang tidak menipis), dan
model ini memprediksi nol produk menipis. Korelasi ketiga fitur
dengan target hampir nol (harga 0.13, total unit 0.06, unit 30
hari 0.17), karena stok dibuat independen dari penjualan. Percobaan
di split yang sama, LogisticRegression dengan class_weight balanced
(macro F1 0.4667, accuracy 0.5417) dan RandomForest (macro F1
0.5819, accuracy 0.7917), tidak cukup untuk disebut perbaikan yang
jujur di test set sekecil ini. Sinyal stok menipis yang dipakai
prototype ini adalah aturannya (stok <= 5) di forecast dan
dashboard, bukan classifier ini. Baseline ini cuma demo pipeline,
bukan forecast buat restock. Versi final wajib latih ulang di data
yang sudah diputuskan pemiliknya.

## Model forecast 7 hari (tanpa leakage, perbandingan multi-model)

`analysis/forecast_model.py`: memprediksi total unit dummy terjual
7 hari ke depan per produk, dari riwayat penjualan harian dummy.
Split BERBASIS WAKTU: tanggal prediksi train 2026-01-31 sampai
2026-05-16 (12.720 sampel), test 2026-05-23 sampai 2026-06-22
(3.720 sampel, targetnya mencakup 2026-05-24 sampai 2026-06-29).
Fitur hanya dari data sebelum tanggal prediksi: lag 1 dan 7 hari,
rata-rata rolling 7/14/30 hari, std 7 hari, tren, hari dalam
minggu, harga dummy, kategori, dan pangsa kanal 30 hari terakhir.
Tidak ada target masa depan yang dipakai sebagai fitur.

Hasil terverifikasi (test set yang sama, data dummy):

| Model | MAE | RMSE | R2 |
|---|---|---|---|
| Naive (rata-rata 7 hari terakhir x 7) | 4.5142 | 5.6774 | 0.1087 |
| Ridge | 3.6317 | 4.5308 | 0.4323 |
| RandomForest (300 trees) | 3.7468 | 4.6679 | 0.3975 |
| HistGradientBoosting | 3.6250 | 4.5044 | 0.4389 |

Model terpilih: HistGradientBoosting, karena MAE test-nya paling
rendah. Model terbaik hanya sedikit lebih baik dari baseline naive,
itu wajar karena deret dummy ini berisik dan stok dibuat independen
dari penjualan. Forecast untuk 7 hari setelah tanggal dummy
terakhir (2026-06-29) mencakup semua 120 produk, total 2.446 unit
dummy, rentang 12 sampai 34 unit per produk, 19 produk berflag
stok menipis.

Cara baca `outputs/forecast_model.json` (skema ini kontrak dengan
repo Full-Stack, jangan ubah nama field): `data_label` selalu
`dummy`; `task` dan `horizon_days` (7) menjelaskan tugasnya;
`split` menjelaskan split berbasis waktu; `models` berisi keempat
model dengan `mae`, `rmse`, `r2`, dan `notes`; `selected_model`
adalah nama model terpilih; `baseline_comparison` membandingkan
dengan baseline naive dan baseline klasifikasi; `forecast` berisi
120 entri dengan `product_id`, `product_name`,
`forecast_units_next_7d`, `recent_30d_units`, `stock_dummy`, dan
`low_stock_flag` (stok dummy <= 5); `limitation` berisi batasan
jujurnya.

## Evaluasi feature engineering (D11)

`analysis/feature_ablation.py`: Ridge yang sama, fitur lengkap
(13 fitur) MAE 3.6317 vs hanya lag (lag1, lag7) MAE 4.5330,
selisih 0.9013. Fitur hasil engineering (rolling mean, std, tren,
hari, harga, kategori, pangsa kanal) membantu di test set dummy
ini. Batasan: satu model dan satu split, data dummy.

## Dashboard

`dashboard/app.py` (Streamlit): indikator bisnis (total unit dummy,
total revenue dummy, baris stok menipis), filter kanal dan produk,
grafik unit dummy harian, jalur upload file buat mengganti CSV
dummy dengan file baru yang kolomnya sama (khusus buat sesi itu),
plus bagian forecast 7 hari: tabel perbandingan model, tabel
forecast 120 produk, dan catatan limitation. Dashboard ini terintegrasi
ke aplikasi web Full-Stack lewat `GET /api/v1/insights`, yang
menampilkan ringkasan bisnis, baseline, dan forecast di halaman
Ringkasan.

## Cara tim lain memakai output-nya

- Full-Stack: baca `outputs/business_summary.json`,
  `outputs/baseline_model.json`, dan `outputs/forecast_model.json`,
  atau sajikan lewat `/api/v1/insights` (lihat `API_CONTRACT.md`).
- Gen AI: pakai label produk/kanal dummy di
  `data/nike_dummy/nike_products_dummy.csv` cuma sebagai konteks
  contoh, jangan pernah dianggap stok atau harga asli.
- Kamus data: `data/nike_dummy/nike_data_dictionary.md` (dataset
  Nike yang dipakai sekarang) dan `data/data_dictionary.md`
  (dataset lama, arsip).

Lihat `CHECKLIST_STATUS.md` untuk status tiap item checklist tech
stack.
