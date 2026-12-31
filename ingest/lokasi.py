"""Daftar lokasi dibaca dari seed dbt, supaya hanya ada satu daftar di repo."""
import csv
from pathlib import Path

BERKAS = Path(__file__).resolve().parents[1] / "dbt_cuaca" / "seeds" / "lokasi.csv"


def daftar():
    with open(BERKAS, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))
