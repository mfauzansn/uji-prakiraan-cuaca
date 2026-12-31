# Seberapa tepat prakiraan cuaca BMKG?

Pipeline harian yang menyimpan prakiraan cuaca BMKG sebelum hilang, menunggu cuacanya benar-benar terjadi, lalu menghitung seberapa jauh melesetnya.
Pertanyaannya datang dari panitia acara luar ruang: **seberapa bisa dipercaya prakiraan untuk besok dan lusa?**

Hasil terbarunya: [laporan/LAPORAN.md](laporan/LAPORAN.md). Arsipnya mulai 31 Desember 2026, jadi angkanya baru layak disimpulkan sesudah
minimal 14 hari.

> Ini **contoh hasil jadi** untuk proyek portofolio Bootcamp Data Engineering anakdata. Kerangka untuk dikerjakan sendiri ada di
> branch [`main`](../../tree/main).

## Alurnya

```mermaid
flowchart LR
  A[BMKG: prakiraan 3 hari] -->|tiap pagi, disimpan mentah| L[data/prakiraan/tanggal/*.json]
  L --> P[(raw_cuaca.prakiraan)]
  N[NASA POWER: terlambat beberapa hari] -->|diminta ulang, upsert| K[(raw_cuaca.aktual)]
  P --> F[fct_prakiraan_harian]
  K --> G[fct_aktual_harian]
  F --> M[mart_penilaian]
  G --> M
  M --> H[mart_ketepatan]
  F --> B[mart_arsip_bolong]
  H --> R[LAPORAN.md]
```

DuckDB, dbt, Python, GitHub Actions. Tidak ada server dan tidak ada API key.

## Menjalankan

```bash
pip install -r requirements.txt
make semua          # arsipkan prakiraan hari ini, ambil cuaca aktual, bangun mart, tulis laporan
make semua-contoh   # sama, dengan 21 hari data REKAAN dari repo, tanpa internet
make uji            # tes ingest
make cek            # delapan cek terhadap hasil akhirnya (jalankan sesudah make semua-contoh)
```

## Keputusan yang diambil

| Masalah di data | Yang dilakukan |
|---|---|
| Prakiraan kemarin tidak bisa diminta lagi | Respons mentah disimpan di repo tiap pagi, terpisah dari langkah lain |
| Satu hari diprakirakan beberapa kali | Semua disimpan; kuncinya lokasi, hari dibuat, dan hari yang diprakirakan |
| Cuaca aktual terbit terlambat, isinya -999 dulu | Dianggap belum ada data, lalu diminta ulang sampai terisi |
| Angka meleset 1 derajat itu bagus atau jelek? | Dibandingkan dengan patokan "sama seperti kemarin" |
| Workflow bisa gagal sehari | Lubangnya ditampilkan di `mart_arsip_bolong` dan di laporan |

Alasan lengkap dan batasannya ada di [docs/desain.md](docs/desain.md).

## Sumber data

- BMKG (Badan Meteorologi, Klimatologi, dan Geofisika), [Data Prakiraan Cuaca Terbuka](https://data.bmkg.go.id/prakiraan-cuaca/).
- NASA Langley Research Center POWER Project, [Daily API](https://power.larc.nasa.gov), data publik.

`data/contoh/` berisi data rekaan buatan program, hanya untuk tes. BMKG dan NASA tidak terlibat dalam proyek ini.
