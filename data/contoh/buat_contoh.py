"""Bangkitkan data REKAAN 21 hari dengan bentuk yang sama seperti BMKG dan NASA POWER, untuk tes dan CI.

Angkanya karangan program (seed tetap). Jangan dipakai untuk menyimpulkan ketepatan BMKG yang sebenarnya.
Satu hari arsip sengaja hilang, dan tiga hari aktual terakhir sengaja -999, supaya dua masalah itu bisa dilatih.
"""
import json
import random
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

FOLDER = Path(__file__).resolve().parent
sys.path.insert(0, str(FOLDER.parents[1] / "ingest"))
from lokasi import daftar  # noqa: E402

R, MULAI, HARI = random.Random(2027), date(2026, 11, 1), 21
aktual = {}
for l in daftar():
    dasar, suhu, hujan = R.uniform(29, 33), {}, {}
    for i in range(-1, HARI + 2):
        t = f"{MULAI + timedelta(days=i):%Y%m%d}"
        basah = R.random() < 0.55
        suhu[t] = round(dasar + R.gauss(-0.8 if basah else 0.7, 0.9), 2)
        hujan[t] = round(R.expovariate(1 / 9) + 1, 2) if basah else round(R.uniform(0, 0.8), 2)
    for i in range(HARI):
        ambil = MULAI + timedelta(days=i)
        if i == 9:
            continue
        slot = []
        for h in range(3):
            t = ambil + timedelta(days=h)
            k = f"{t:%Y%m%d}"
            maks = suhu[k] + R.gauss(0, 0.7 + 0.35 * h)
            basah = (hujan[k] >= 1) if R.random() < 0.85 - 0.08 * h else (hujan[k] < 1)
            jam_hari = []
            for jam in range(8 if h == 0 else 2, 24, 3):
                w = datetime(t.year, t.month, t.day, jam)
                kena = basah and jam in (14, 17)
                jam_hari.append({"local_datetime": f"{w:%Y-%m-%d %H:%M:%S}", "t": round(maks - abs(jam - 14) * 0.6),
                                 "weather": 61 if kena else 3, "weather_desc": "Hujan Ringan" if kena else "Berawan"})
            slot.append(jam_hari)
        f = FOLDER / "prakiraan" / f"{ambil}" / f"{l['adm4']}.json"
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps({"keterangan": "REKAAN", "lokasi": {"adm4": l["adm4"]}, "data": [{"cuaca": slot}]}), encoding="utf-8")
    for i in range(HARI - 1, HARI + 2):
        t = f"{MULAI + timedelta(days=i):%Y%m%d}"
        suhu[t] = hujan[t] = -999.0
    aktual[l["adm4"]] = {"T2M_MAX": suhu, "PRECTOTCORR": hujan}
(FOLDER / "aktual.json").write_text(json.dumps(aktual), encoding="utf-8")
