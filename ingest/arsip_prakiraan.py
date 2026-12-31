"""Simpan prakiraan cuaca BMKG hari ini sebagai berkas mentah: data/prakiraan/<tanggal>/<adm4>.json.

BMKG hanya menampilkan prakiraan untuk tiga hari ke depan, dan isinya diperbarui terus. Prakiraan yang dibuat kemarin tidak bisa
diminta lagi. Karena itu langkah ini dipisah dari yang lain dan dijalankan tiap hari sejak hari pertama.

- berkas yang sudah ada tidak ditimpa: yang dinilai adalah prakiraan pertama yang terlihat di hari itu;
- satu lokasi yang gagal tidak membatalkan lokasi lain, tapi skrip selesai dengan status gagal supaya terlihat.

Sumber: BMKG (Badan Meteorologi, Klimatologi, dan Geofisika), https://data.bmkg.go.id/prakiraan-cuaca. Batasnya 60 permintaan per
menit per IP, dan BMKG wajib ditulis sebagai sumber.
"""
import argparse
import json
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests

from lokasi import daftar

URL = "https://api.bmkg.go.id/publik/prakiraan-cuaca"
WIB = timezone(timedelta(hours=7))


def panggil(adm4, coba=4):
    for i in range(coba):
        try:
            r = requests.get(URL, params={"adm4": adm4}, timeout=(15, 45))
            r.raise_for_status()
            isi = r.json()
            if not [s for hari in isi["data"][0]["cuaca"] for s in hari]:
                raise ValueError("prakiraan kosong")
            return isi
        except (requests.RequestException, KeyError, IndexError, ValueError):
            if i == coba - 1:
                raise
            time.sleep(3 * 2 ** i)


def arsipkan(folder, tanggal=None):
    tujuan = Path(folder) / (tanggal or f"{datetime.now(WIB):%Y-%m-%d}")
    baru, gagal = 0, []
    for l in daftar():
        berkas = tujuan / f"{l['adm4']}.json"
        if berkas.exists():
            continue
        try:
            isi = panggil(l["adm4"])
        except Exception as e:
            gagal.append(f"{l['kota']} ({type(e).__name__})")
            continue
        tujuan.mkdir(parents=True, exist_ok=True)
        berkas.write_text(json.dumps(isi, ensure_ascii=False), encoding="utf-8")
        baru += 1
        time.sleep(1)
    return baru, gagal


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--folder", default="data/prakiraan")
    baru, gagal = arsipkan(a.parse_args().folder)
    print(f"{baru} lokasi diarsipkan")
    if gagal:
        sys.exit("Gagal: " + ", ".join(gagal))
