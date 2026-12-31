"""Ambil suhu maksimum dan curah hujan harian yang benar-benar terjadi, dari NASA POWER, ke raw_cuaca.aktual.

- NASA POWER terlambat beberapa hari. Hari yang belum ada berisi -999, dan itu penanda "belum ada data", bukan suhu;
- angka yang sudah terbit masih bisa direvisi, jadi rentangnya selalu diminta ulang dari awal arsip dan di-upsert;
- yang diminta mulai satu hari sebelum arsip pertama, karena hari itu dipakai sebagai patokan pembanding.

Sumber: NASA Langley Research Center POWER Project, https://power.larc.nasa.gov (data publik; mohon cantumkan sumber).
"""
import argparse
import json
import time
from datetime import date, timedelta
from pathlib import Path

import duckdb
import requests

from lokasi import daftar

URL = "https://power.larc.nasa.gov/api/temporal/daily/point"


def panggil(lintang, bujur, mulai, akhir, coba=4):
    for i in range(coba):
        try:
            r = requests.get(URL, timeout=(15, 60), params={
                "parameters": "T2M_MAX,PRECTOTCORR", "community": "RE", "latitude": lintang, "longitude": bujur,
                "start": f"{mulai:%Y%m%d}", "end": f"{akhir:%Y%m%d}", "format": "JSON"})
            r.raise_for_status()
            return r.json()["properties"]["parameter"]
        except (requests.RequestException, KeyError, ValueError):
            if i == coba - 1:
                raise
            time.sleep(3 * 2 ** i)


def simpan(gudang, per_lokasi):
    con = duckdb.connect(str(gudang))
    con.execute("CREATE SCHEMA IF NOT EXISTS raw_cuaca")
    con.execute("""CREATE TABLE IF NOT EXISTS raw_cuaca.aktual (adm4 VARCHAR, tanggal DATE, t2m_max DOUBLE, prectotcorr DOUBLE,
                   PRIMARY KEY (adm4, tanggal))""")
    for adm4, p in per_lokasi.items():
        con.executemany("INSERT OR REPLACE INTO raw_cuaca.aktual VALUES (?, strptime(?, '%Y%m%d'), ?, ?)",
                        [[adm4, t, suhu, p["PRECTOTCORR"][t]] for t, suhu in p["T2M_MAX"].items()])
    n = con.execute("SELECT count(*) FILTER (WHERE t2m_max <> -999) FROM raw_cuaca.aktual").fetchone()[0]
    con.close()
    return n


def awal_arsip(gudang):
    con = duckdb.connect(str(gudang), read_only=True)
    t = con.execute("SELECT min(diambil)::DATE FROM raw_cuaca.prakiraan").fetchone()[0]
    con.close()
    return t


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--gudang", default="warehouse.duckdb")
    a.add_argument("--berkas", help="muat berkas JSON, tanpa internet")
    arg = a.parse_args()
    if arg.berkas:
        isi = json.loads(Path(arg.berkas).read_text(encoding="utf-8"))
    else:
        mulai = awal_arsip(arg.gudang) - timedelta(days=1)
        isi = {l["adm4"]: panggil(l["lintang"], l["bujur"], mulai, date.today()) for l in daftar()}
    print(simpan(arg.gudang, isi), "hari-lokasi dengan cuaca aktual")
