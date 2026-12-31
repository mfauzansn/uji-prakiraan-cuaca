-- Tiap prakiraan dipasangkan dengan kejadiannya, dan dengan patokan paling sederhana: "sama seperti kemarin".
-- Prakiraan baru berguna kalau lebih tepat daripada patokan itu.
select
    p.adm4,
    l.kota,
    p.diambil,
    p.tanggal,
    p.hari_ke_depan,
    p.suhu_maks as suhu_prakiraan,
    a.suhu_maks as suhu_aktual,
    k.suhu_maks as suhu_patokan,
    abs(p.suhu_maks - a.suhu_maks) as meleset_prakiraan,
    abs(k.suhu_maks - a.suhu_maks) as meleset_patokan,
    p.hujan = a.hujan as hujan_benar_prakiraan,
    k.hujan = a.hujan as hujan_benar_patokan,
    a.hujan as hujan_aktual
from {{ ref('fct_prakiraan_harian') }} p
join {{ ref('lokasi') }} l using (adm4)
join {{ ref('fct_aktual_harian') }} a on a.adm4 = p.adm4 and a.tanggal = p.tanggal
join {{ ref('fct_aktual_harian') }} k on k.adm4 = p.adm4 and k.tanggal = p.diambil - 1
