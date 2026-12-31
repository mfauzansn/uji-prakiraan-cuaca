-- VERSI AWAL. Query-nya jalan, tapi pikirkan dua hal:
-- * di sini prakiraan yang dibuat lusa, kemarin, dan pagi ini tercampur jadi satu angka. Bagaimana menilainya nanti?
-- * arsip yang diambil malam tidak memuat jam siang hari itu. Adilkah suhu tertingginya dinilai?
select
    adm4,
    cast(waktu_lokal as date) as tanggal,
    max(suhu) as suhu_maks,
    bool_or(hujan) as hujan
from {{ ref('stg_bmkg__prakiraan') }}
group by all
