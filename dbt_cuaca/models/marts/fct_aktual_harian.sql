select
    adm4,
    tanggal,
    suhu_maks,
    curah_hujan_mm,
    curah_hujan_mm >= {{ var('hujan_mm') }} as hujan
from {{ ref('stg_nasa__aktual') }}
where suhu_maks is not null and curah_hujan_mm is not null
