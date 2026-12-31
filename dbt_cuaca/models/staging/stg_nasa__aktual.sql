-- -999 adalah penanda "belum ada data". Kalau lolos sebagai angka, rata-ratanya jadi ngawur tanpa galat apa pun.
select
    adm4,
    tanggal,
    nullif(t2m_max, -999) as suhu_maks,
    nullif(prectotcorr, -999) as curah_hujan_mm
from {{ source('cuaca', 'aktual') }}
