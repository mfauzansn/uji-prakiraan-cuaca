-- Grain: satu baris per lokasi, hari prakiraan dibuat, dan hari yang diprakirakan.
select
    adm4,
    diambil,
    cast(waktu_lokal as date) as tanggal,
    date_diff('day', diambil, cast(waktu_lokal as date)) as hari_ke_depan,
    max(suhu) as suhu_maks,
    bool_or(hujan) as hujan,
    count(*) filter (where hour(waktu_lokal) between 10 and 17) as jam_siang
from {{ ref('stg_bmkg__prakiraan') }}
group by all
-- Suhu tertinggi terjadi siang hari. Arsip yang diambil malam tidak lagi memuat siang hari itu, jadi tidak adil dinilai.
having jam_siang >= 2
