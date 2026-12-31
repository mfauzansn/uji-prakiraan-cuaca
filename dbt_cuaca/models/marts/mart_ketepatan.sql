select
    hari_ke_depan,
    count(*) as jumlah,
    count(distinct tanggal) as hari,
    avg(meleset_prakiraan) as suhu_meleset_prakiraan,
    avg(meleset_patokan) as suhu_meleset_patokan,
    avg(cast(hujan_benar_prakiraan as int)) as hujan_benar_prakiraan,
    avg(cast(hujan_benar_patokan as int)) as hujan_benar_patokan,
    avg(cast(hujan_aktual as int)) as bagian_hari_hujan,
    count(distinct tanggal) >= {{ var('hari_minimal') }} as cukup_data
from {{ ref('mart_penilaian') }}
group by hari_ke_depan
