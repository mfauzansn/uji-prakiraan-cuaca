# Seberapa tepat prakiraan cuaca? (kerangka)

Proyek portofolio data engineering dengan data asli yang **hilang kalau tidak disimpan**. BMKG hanya menampilkan prakiraan tiga hari ke depan, dan
prakiraan kemarin tidak bisa diminta lagi. Pipeline yang kamu bangun menyimpannya tiap pagi, menunggu cuacanya benar-benar terjadi, lalu menjawab
pertanyaan panitia acara luar ruang: **seberapa bisa dipercaya prakiraan untuk besok dan lusa?**

## Mulai hari ini juga

1. Klik **Use this template → Create a new repository**.
2. Di repo barumu, buka **Actions**, pilih **arsip**, lalu klik **Run workflow**. Sesudah itu ia jalan sendiri tiap pagi. Makin cepat dinyalakan, makin
   panjang arsipmu. Folder `data/prakiraan/` sudah berisi arsip sejak 31 Desember 2026 sampai hari kamu menyalin repo ini.
3. Buka repo di Codespaces atau laptop (Python 3.12), lalu jalankan dengan data contoh:

   ```bash
   pip install -r requirements.txt
   make semua-contoh
   make cek
   ```

Data contohnya **rekaan** (21 hari), dipakai supaya kamu bisa menulis dan menguji model tanpa menunggu tiga minggu. Jangan mengutip angkanya.

`make cek` menulis `LULUS` atau `BELUM` untuk delapan syarat. Di awal semuanya masih `BELUM`, dan itu wajar.

## Tahapnya

| Tahap | Yang jadi | Cek yang jadi LULUS |
|---|---|---|
| 1. Nyalakan arsip, kenali datanya | workflow `arsip` hijau, `docs/desain.md` terisi | - |
| 2. Muat arsip yang aman diulang | kunci, upsert, dua tes baru | muat dua kali tidak dobel |
| 3. Cuaca aktual | `raw_cuaca.aktual` dari NASA POWER, dengan -999 yang ditangani | penanda minus 999 dibuang |
| 4. Model dan penilaian | dua fakta dan tiga mart, beserta tesnya | prakiraan lama, grain, patokan, ketepatan, arsip bolong |
| 5. Laporan | `laporan/LAPORAN.md` dan grafiknya | laporan ada |
| 6. Jalan sendiri | workflow lengkap di GitHub Actions, dan DAG Airflow | - |
| 7. README | README ini diganti dengan ceritamu sendiri | - |

Panduan tiap tahap ada di LMS, kelas Bootcamp Data Engineering, sesi **Proyek data asli**.

## Nama tabel yang diharapkan

`make cek` dan `laporan/buat_laporan.py` membaca nama tabel dan kolom ini. Isinya kamu yang menulis.

| Tabel di skema `marts` | Kolom |
|---|---|
| `fct_prakiraan_harian` | `adm4`, `diambil`, `tanggal`, `hari_ke_depan`, `suhu_maks`, `hujan` |
| `fct_aktual_harian` | `adm4`, `tanggal`, `suhu_maks`, `curah_hujan_mm`, `hujan` |
| `mart_penilaian` | `adm4`, `diambil`, `tanggal`, `hari_ke_depan`, `suhu_prakiraan`, `suhu_aktual`, `suhu_patokan`, `meleset_prakiraan`, `meleset_patokan`, `hujan_benar_prakiraan`, `hujan_benar_patokan`, `hujan_aktual` |
| `mart_ketepatan` | `hari_ke_depan`, `jumlah`, `hari`, `suhu_meleset_prakiraan`, `suhu_meleset_patokan`, `hujan_benar_prakiraan`, `hujan_benar_patokan`, `bagian_hari_hujan`, `cukup_data` |
| `mart_arsip_bolong` | `tanggal`, `adm4` |

Patokan artinya tebakan paling sederhana: cuaca sama seperti sehari sebelum prakiraan dibuat.

## Contoh hasil jadi

Branch [`contoh-jadi`](https://github.com/mfauzansn/uji-prakiraan-cuaca/tree/contoh-jadi) berisi satu cara menyelesaikannya. Buka sesudah kamu mencoba tiap tahap sendiri. Kalau dipakai untuk
portofolio, tulis bagian mana yang kamu kerjakan dan apa yang kamu ubah, karena itulah yang ditanyakan saat interview.

## Sumber data

- BMKG (Badan Meteorologi, Klimatologi, dan Geofisika), [Data Prakiraan Cuaca Terbuka](https://data.bmkg.go.id/prakiraan-cuaca/). BMKG wajib ditulis sebagai sumber.
- NASA Langley Research Center POWER Project, [Daily API](https://power.larc.nasa.gov), data publik.

BMKG dan NASA tidak terlibat dalam proyek ini.
