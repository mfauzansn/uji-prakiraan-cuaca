-- -999 yang lolos, atau suhu dalam Fahrenheit, tertangkap di sini.
select 'prakiraan' as asal, adm4, tanggal, suhu_maks from {{ ref('fct_prakiraan_harian') }} where suhu_maks not between 10 and 45
union all
select 'aktual', adm4, tanggal, suhu_maks from {{ ref('fct_aktual_harian') }} where suhu_maks not between 10 and 45
