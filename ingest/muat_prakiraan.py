"""Muat berkas arsip prakiraan ke raw_cuaca.prakiraan. VERSI AWAL: jalan, tapi belum aman diulang.

Yang kamu perbaiki di Tahap 2: tentukan kuncinya, lalu upsert. Hati-hati, satu hari yang sama diprakirakan beberapa kali
(kemarin lusa, kemarin, dan pagi ini), dan semuanya harus tetap tersimpan.
"""
import argparse
import json
from pathlib import Path

import duckdb
import pandas as pd


def muat(gudang, folder):
    baris = []
    for f in sorted(Path(folder).glob("*/*.json")):
        isi = json.loads(f.read_text(encoding="utf-8"))
        for s in (s for hari in isi["data"][0]["cuaca"] for s in hari):
            baris.append((isi["lokasi"]["adm4"], f.parent.name, s["local_datetime"], json.dumps(s, ensure_ascii=False)))
    con = duckdb.connect(str(gudang))
    con.execute("CREATE SCHEMA IF NOT EXISTS raw_cuaca")
    con.execute("CREATE TABLE IF NOT EXISTS raw_cuaca.prakiraan (adm4 VARCHAR, diambil VARCHAR, waktu_lokal VARCHAR, isi JSON)")
    datang = pd.DataFrame(baris, columns=["adm4", "diambil", "waktu_lokal", "isi"], dtype=object)  # noqa: F841  (dibaca DuckDB)
    con.execute("INSERT INTO raw_cuaca.prakiraan SELECT * FROM datang")
    n, hari = con.execute("SELECT count(*), count(DISTINCT diambil) FROM raw_cuaca.prakiraan").fetchone()
    con.close()
    return n, hari


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--gudang", default="warehouse.duckdb")
    a.add_argument("--folder", default="data/prakiraan")
    arg = a.parse_args()
    n, hari = muat(arg.gudang, arg.folder)
    print(f"{n} jam prakiraan dari {hari} hari arsip")
