-- Hari dan lokasi yang prakiraannya tidak sempat diarsipkan. Lubang ini permanen, jadi harus terlihat.
with rentang as (select min(diambil) as awal, max(diambil) as akhir from {{ ref('stg_bmkg__prakiraan') }}),
hari as (select cast(unnest(generate_series(awal, akhir, interval 1 day)) as date) as tanggal from rentang)
select h.tanggal, l.adm4, l.kota
from hari h
cross join {{ ref('lokasi') }} l
anti join {{ ref('stg_bmkg__prakiraan') }} p on p.adm4 = l.adm4 and p.diambil = h.tanggal
