# Prototype Data Science (Capstone Authenkixx)

Ini masih prototype, ya. Dibuat oleh kerb0y. Semua datanya
dummy. Nggak ada data asli UMKM, nggak ada data customer, nggak ada
password, dan nggak ada sinkronisasi otomatis ke platform lain.

## Yang berubah: data Nike dummy (25 Oktober 2026)

- Dataset lama 600 baris sudah diganti output-nya dengan dataset
  Nike dummy: 120 produk, 86.400 baris penjualan dummy
  (120 produk x 4 kanal x 180 hari dummy, 2026-01-01 sampai
  2026-06-29), total 82.526 unit dummy dan revenue dummy
  Rp 186.375.340.000. Script barunya:
  `analysis/wrangle_analyze_nike.py` dan
  `analysis/baseline_model_nike.py`, output-nya tetap ke
  `outputs/business_summary.json` dan `outputs/baseline_model.json`
  supaya backend Full-Stack nggak perlu diubah.
- Baseline-nya juga berubah definisi (jujur ditulis di bawah),
  karena dataset Nike nggak punya trayektori stok harian, jadi
  target minggu depan yang lama nggak bisa dihitung dari data ini.
- File dataset lama (`data/dummy_inventory_sales.csv` dan script
  lamanya) dibiarkan utuh sebagai arsip, bukan dihapus, tapi
  output yang dipakai sekarang adalah dari dataset Nike.

## Masalahnya dan peran data di sini

Pemilik toko itu nggak bisa lihat dalam satu tempat, produk dummy
mana yang laku, kanal mana yang paling laku, atau stok mana yang
mulai menipis. Data menjawab itu dengan mengubah catatan
inventory/penjualan dummy jadi total, breakdown per kanal dan
produk, sinyal stok menipis, dan model baseline stok menipis yang
bisa dipakai tim lain dalam bentuk JSON. Keputusan beneran tetap
harus nunggu data asli yang diputuskan pemiliknya, nggak ada
pihak luar yang perlu ditunggu.

## Pertanyaan bisnis (dijawab pakai data dummy)

1. Kanal mana yang menjual unit dummy paling banyak?
2. Produk dummy mana yang paling laku, dan mana yang stoknya menipis?
3. Di hari atau minggu dummy mana stok paling rendah?

## Cara jalanin

```bash
python -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python analysis/generate_nike_dummy.py     # bikin ulang dataset Nike dummy (seed 42)
.venv/bin/python analysis/wrangle_analyze_nike.py    # -> outputs/business_summary.json
.venv/bin/python analysis/baseline_model_nike.py     # -> outputs/baseline_model.json
.venv/bin/python analysis/forecast_model.py          # -> outputs/forecast_model.json
.venv/bin/python tests/verify_outputs.py             # cek semua output JSON lawan file dummy
.venv/bin/streamlit run dashboard/app.py             # dashboard interaktif
```

Versi yang terverifikasi jalan di 2 Desember 2026: Python 3.12.3,
pandas 3.1.2, scikit-learn 1.9.1, streamlit 1.68.0.

## Data (cuma dummy, sudah dilabeli)

- `data/nike_dummy/nike_products_dummy.csv`: 120 produk Nike dummy
  (Sneakers 48, Running 30, Trail Running 18, Sandal dan Clogs 12,
  Basketball 6, Training 6), harga dummy Rp 513.000 sampai
  Rp 3.984.000, stok dummy 0 sampai 60.
- `data/nike_dummy/nike_sales_dummy.csv`: 86.400 baris, tanggal
  dummy 2026-01-01 sampai 2026-06-29, 120 produk x 4 label kanal
  (Instagram, Facebook, Carousell, Shopee) x 180 hari.
- `data/nike_dummy/nike_data_dictionary.md`: definisi kolom
  lengkap, sumbernya (dibuat oleh
  `analysis/generate_nike_dummy.py`, seed 42), dan batasannya.
  Nilai kanal itu cuma label, bukan bukti penjualan di kanal itu
  dan bukan sinkronisasi.
- Dataset lama `data/dummy_inventory_sales.csv` (600 baris,
  September 2026 dummy, 5 produk) masih ada sebagai arsip, tapi
  bukan lagi sumber output yang dipakai.
- Batasan: di dataset Nike ini, stok adalah stok dummy saat ini
  per produk, bukan trayektori stok harian, jadi nggak bisa
  menghitung stok akhir per hari dari file penjualan. Di dataset
  ini sengaja nggak ada data customer, pesanan, pembayaran, atau
  pengiriman.

## Data wrangling

`analysis/wrangle_analyze_nike.py`: parsing tanggal dummy,
memastikan nggak ada nilai yang hilang, menghitung revenue dummy
(unit x harga dummy), terus diagregasi per kanal, kategori, dan
produk. Stok menipis dihitung dari stok dummy saat ini per produk
(<= 5), bukan dari stok akhir harian, karena file penjualan Nike
nggak punya trayektori stok.

## Temuan dan rekomendasi (data dummy saja)

Sudah diverifikasi dengan menjalankan `wrangle_analyze_nike.py`
di dataset Nike dummy:

- Total unit dummy terjual: 82.526. Total revenue dummy:
  Rp 186.375.340.000 (harga dummy x unit dummy, BUKAN revenue asli,
  dan volumenya sengaja besar buat pemodelan, bukan gambaran toko
  asli).
- Unit per kanal (dummy): Instagram 23.254, Facebook 21.288,
  Shopee 20.425, Carousell 17.559. Instagram paling tinggi di
  dataset dummy ini.
- Unit per kategori (dummy): Sneakers 37.346, Running 21.849,
  Trail Running 9.824, Sandal dan Clogs 7.082, Basketball 3.489,
  Training 2.936.
- Baris penjualan untuk produk stok menipis dummy (stok saat ini
  <= 5): 21.600 dari 86.400 baris.
- Stok dummy saat ini: 120 produk, 90 tersedia, 24 menipis, 6 habis.

Rekomendasi (cuma sinyal dummy, konfirmasi dulu pakai data asli):
1. Restock produk dummy yang stoknya menipis atau habis sebelum
   makin banyak yang nol.
2. Fokus cek restock ke kanal dan kategori dengan unit dummy
   tertinggi, tapi jangan anggap ranking dummy ini sebagai ranking
   yang asli.
3. Pertahankan satu data induk inventory supaya label kanal nggak
   saling melenceng, dan jangan tambahkan sinkronisasi otomatis di
   prototype ini.

## Model baseline (tanpa leakage)

`analysis/baseline_model_nike.py`: memprediksi apakah sebuah
produk sedang stok menipis (stok dummy saat ini <= 5), dari harga
dummy, total unit dummy terjual 180 hari, dan unit dummy 30 hari
terakhir. Split stratified 80/20, random_state 42 (train 96 baris,
test 24 baris), dan scaler-nya cuma di-fit di data training, jadi
nggak ada informasi test yang bocor ke training. Modelnya:
LogisticRegression baseline.

Hasil terverifikasi (data dummy):
- Accuracy (test): 0.7500
- Macro F1 (test): 0.4286
- Test positive rate: 0.2500

Batasan yang jujur: accuracy 0.75 ini sama dengan sekadar menebak
semua produk tidak menipis (75 persen produk memang tidak menipis),
dan macro F1 yang rendah menunjukkan model ini praktis nggak
menangkap produk menipis. Itu masuk akal, karena di generator
dummy ini stok dibuat independen dari penjualan, jadi penjualan
nggak bisa memprediksi stok. Dicek 3 Des 2026: korelasi ketiga
fitur dengan target hampir nol (harga -0.03, total unit 0.06,
unit 30 hari 0.03), dan percobaan di split yang sama (Logistic
Regression dengan class_weight balanced dan RandomForest) tidak
memperbaiki secara jujur (macro F1 0.4167 dan 0.4958 di test set
yang cuma 24 baris), jadi modelnya dibiarkan apa adanya dan
kekurangannya ditulis di sini. Sinyal stok menipis yang benar-benar
dipakai prototipe ini adalah aturannya (stok <= 5) di forecast dan
dashboard, bukan classifier ini. Baseline ini cuma demo pipeline,
bukan forecast yang bisa langsung dipakai buat restock, dan
nggak bisa dibandingkan dengan baseline mingguan lama (accuracy
0.7833, macro F1 0.7044) karena target dan datanya sudah berubah.
Versi final wajib latih ulang di data yang sudah diputuskan
pemiliknya dan membandingkan model dengan benar.

## Model forecast 7 hari (tanpa leakage, perbandingan multi-model)

`analysis/forecast_model.py`: memprediksi total unit dummy terjual
7 hari ke depan per produk, dari riwayat penjualan harian dummy.
Split BERBASIS WAKTU: tanggal prediksi train 2026-01-31 sampai
2026-05-16 (12.720 sampel), test 2026-05-23 sampai 2026-06-22
(3.720 sampel, targetnya mencakup 2026-05-24 sampai 2026-06-29,
30 hari terakhir data dummy). Fitur hanya dari data sebelum
tanggal prediksi: lag 1 dan 7 hari, rata-rata rolling 7/14/30 hari,
std 7 hari, tren, hari dalam minggu, harga dummy, kategori, dan
pangsa kanal 30 hari terakhir. Tidak ada target masa depan yang
dipakai sebagai fitur.

Hasil terverifikasi (test set yang sama, data dummy):

| Model | MAE | RMSE | R2 |
|---|---|---|---|
| Naive (rata-rata 7 hari terakhir x 7) | 5.0616 | 6.5053 | 0.1538 |
| Ridge | 3.9856 | 5.0363 | 0.4928 |
| RandomForest (300 trees) | 4.3267 | 5.4046 | 0.4159 |
| HistGradientBoosting | 4.0794 | 5.1556 | 0.4685 |

Model terpilih: Ridge, karena MAE test-nya paling rendah. Ridge
hanya sedikit lebih baik dari baseline naive, itu wajar karena
deret dummy ini berisik dan stok dibuat independen dari penjualan.
Forecast untuk 7 hari setelah tanggal dummy terakhir (2026-06-29)
mencakup semua 120 produk, total 3.158 unit dummy, rentang 18
sampai 38 unit per produk, 30 produk berflag stok menipis.

Cara baca `outputs/forecast_model.json` (skema ini kontrak dengan
repo Full-Stack, jangan ubah nama field): `data_label` selalu
`dummy`; `task` dan `horizon_days` (7) menjelaskan tugasnya;
`split` menjelaskan split berbasis waktu; `models` berisi keempat
model dengan `mae`, `rmse`, `r2`, dan `notes`; `selected_model`
adalah nama model terpilih; `baseline_comparison` membandingkan
dengan baseline naive dan baseline klasifikasi lama;
`forecast` berisi 120 entri dengan `product_id`, `product_name`,
`forecast_units_next_7d`, `recent_30d_units`, `stock_dummy`, dan
`low_stock_flag` (stok dummy <= 5); `limitation` berisi batasan
jujurnya. File ini dibaca backend Full-Stack sebagai sumber
dashboard utama MVP; Streamlit hanya tampilan interaktif tambahan.

## Dashboard

`dashboard/app.py` (Streamlit): indikator bisnis (total unit dummy,
total revenue dummy, baris stok menipis), filter kanal dan produk,
grafik unit dummy harian, jalur upload file buat mengganti CSV
dummy dengan file baru yang kolomnya sama, khusus buat sesi itu,
plus bagian forecast 7 hari: tabel perbandingan model, tabel
forecast 120 produk (forecast 7 hari, stok dummy saat ini, flag
stok menipis, dengan filter hanya produk menipis), dan catatan
limitation. Dashboard ini membaca dataset Nike dummy dan
`outputs/forecast_model.json` kalau file itu ada. Dashboard ini
masih kerangka buat versi final: belum tertanam di web app
Full-Stack (nempelinnya masih kerjaan terbuka, titik konsumsi
yang disepakati adalah `outputs/business_summary.json`,
`outputs/baseline_model.json`, `outputs/forecast_model.json`, dan
endpoint backend `/api/v1/insights`, yang sudah disajikan).

## Cara tim lain memakai output-nya

- Full-Stack: baca `outputs/business_summary.json` buat insights,
  atau sajikan lewat `/api/v1/insights` (sudah, lihat
  `API_CONTRACT.md`). `outputs/forecast_model.json` juga tersedia
  buat dibaca backend dengan skema yang sama (lihat bagian forecast
  di atas); wiring-nya ke `/api/v1/insights` masih kerjaan terbuka
  di repo Full-Stack.
- Gen AI: pakai label produk/kanal dummy di
  `data/nike_dummy/nike_products_dummy.csv` cuma sebagai konteks
  contoh, jangan pernah dianggap stok atau harga asli.
- Kamus data: `data/nike_dummy/nike_data_dictionary.md` (dataset
  Nike yang dipakai sekarang) dan `data/data_dictionary.md`
  (dataset lama, arsip).

## Disclaimer

Lihat CHECKLIST_STATUS.md di repo ini. Fase 1 bukan versi final.
Target akhirnya adalah menyesuaikan dokumen use case Authenkixx dan
memenuhi semua checklist Main Quest buat Full-Stack, Gen AI, dan
Data Science. Fase 1 belum mengklaim sudah memenuhi semuanya.
