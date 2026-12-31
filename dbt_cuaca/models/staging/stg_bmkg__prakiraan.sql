select
    adm4,
    cast(diambil as date) as diambil,
    cast(waktu_lokal as timestamp) as waktu_lokal,
    cast(isi ->> '$.t' as double) as suhu,
    isi ->> '$.weather_desc' as cuaca,
    (isi ->> '$.weather_desc') ilike '%hujan%' or (isi ->> '$.weather_desc') ilike '%petir%' as hujan
from {{ source('cuaca', 'prakiraan') }}
