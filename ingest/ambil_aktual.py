"""Tahap 3: ambil cuaca yang benar-benar terjadi dari NASA POWER ke raw_cuaca.aktual. Pemanggil API-nya sudah ada, simpan() belum.

Yang perlu kamu tangani:
- NASA POWER terlambat beberapa hari. Hari yang belum ada berisi -999. Simpan apa adanya di raw, bersihkan di staging;
- hari yang tadinya -999 akan terisi belakangan, jadi muatan berikutnya harus menggantinya;
- jaringan bisa putus. Tambahkan percobaan ulang di panggil().

Kolom raw_cuaca.aktual yang dipakai README: adm4, tanggal (DATE), t2m_max, prectotcorr.

Sumber: NASA Langley Research Center POWER Project, https://power.larc.nasa.gov (data publik; mohon cantumkan sumber).
"""
import argparse
import json
from datetime import date, timedelta
from pathlib import Path

import requests

from lokasi import daftar

URL = "https://power.larc.nasa.gov/api/temporal/daily/point"


def panggil(lintang, bujur, mulai, akhir):
    """Hasilnya {"T2M_MAX": {"20261231": 30.1, ...}, "PRECTOTCORR": {"20261231": 4.2, ...}}."""
    r = requests.get(URL, timeout=60, params={
        "parameters": "T2M_MAX,PRECTOTCORR", "community": "RE", "latitude": lintang, "longitude": bujur,
        "start": f"{mulai:%Y%m%d}", "end": f"{akhir:%Y%m%d}", "format": "JSON"})
    r.raise_for_status()
    return r.json()["properties"]["parameter"]


def simpan(gudang, per_lokasi):
    raise SystemExit("Tahap 3: fungsi simpan() di ingest/ambil_aktual.py belum ditulis.")


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--gudang", default="warehouse.duckdb")
    a.add_argument("--berkas", help="muat berkas JSON, tanpa internet")
    arg = a.parse_args()
    if arg.berkas:
        isi = json.loads(Path(arg.berkas).read_text(encoding="utf-8"))
    else:
        # Mulai sehari sebelum arsip pertama: hari itu dipakai sebagai patokan "sama seperti kemarin".
        awal = date.fromisoformat(min(f.name for f in Path("data/prakiraan").iterdir() if f.is_dir()))
        isi = {l["adm4"]: panggil(l["lintang"], l["bujur"], awal - timedelta(days=1), date.today()) for l in daftar()}
    print(simpan(arg.gudang, isi), "hari-lokasi dengan cuaca aktual")
