# Desain: uji prakiraan cuaca

## Pemakai dan keputusannya

Panitia acara luar ruang yang harus memutuskan H-2 apakah menyewa tenda. Mereka sudah melihat prakiraan BMKG. Mereka belum tahu seberapa sering
prakiraan dua hari ke depan meleset.

## Grain

- `fct_prakiraan_harian`: satu baris per lokasi, hari prakiraan dibuat, dan hari yang diprakirakan.
- `fct_aktual_harian`: satu baris per lokasi dan hari.
- `mart_penilaian`: satu baris per prakiraan yang sudah bisa dinilai.

## Kenapa begini

**Arsip dulu, olah belakangan.** Prakiraan yang tidak disimpan hari ini hilang selamanya, sedangkan modelnya bisa ditulis kapan saja. Karena itu
langkah arsip tidak bergantung pada dbt atau NASA: keduanya boleh gagal tanpa membuat lubang di arsip.

**Berkas mentah di repo.** Enam berkas kecil per hari, sekitar 50 KB. Untuk ukuran ini Git cukup, dan riwayatnya terbaca siapa saja. Kalau lokasinya
ratusan, pindahkan ke object storage.

**Patokan.** Angka "meleset 1 derajat" tidak berarti apa-apa sendirian. Suhu di Indonesia memang jarang berubah jauh, jadi menebak "sama seperti
kemarin" pun sering dekat. Patokannya memakai hari sebelum prakiraan dibuat, karena hanya itu yang sudah diketahui saat memutuskan.

**Hanya arsip yang memuat siang hari.** Prakiraan yang diambil malam tidak lagi memuat jam 10 sampai 17 hari itu, jadi suhu tertingginya tidak
terlihat dan barisnya tidak dinilai.

## Kalau gagal

| Yang gagal | Akibat | Yang dilakukan |
|---|---|---|
| BMKG tidak bisa dihubungi untuk satu kota | Kota lain tetap tersimpan, workflow merah | Jalankan ulang di hari yang sama; yang sudah ada tidak ditimpa |
| Workflow mati sehari | Lubang permanen | Tercatat di `mart_arsip_bolong` |
| NASA terlambat | Prakiraan belum dinilai | Otomatis terisi di muatan berikutnya |

## Batasan

- NASA POWER adalah hasil satelit dan model untuk kotak seluas puluhan kilometer, tidak sama dengan termometer di kelurahan yang diprakirakan.
  Hasilnya dibaca sebagai "seberapa cocok dua sumber", belum sebagai nilai untuk BMKG.
- Enam kelurahan di enam kota tidak mewakili seluruh Indonesia.
- Musim hujan dan kemarau perlu dinilai terpisah kalau arsipnya sudah setahun.
