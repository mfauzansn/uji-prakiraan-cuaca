"""Cek mandiri. Jalankan sesudah `make semua-contoh`, supaya datanya cukup untuk dinilai.

Yang diperiksa adalah hasilnya, jadi cara menulis kodenya bebas selama nama tabelnya sama dengan daftar di README.
"""
import subprocess
import sys
import tempfile
from pathlib import Path

import duckdb

AKAR = Path(__file__).resolve().parent
GUDANG = AKAR / "warehouse.duckdb"
CONTOH = AKAR / "data" / "contoh" / "prakiraan"


def satu(sql, gudang=GUDANG):
    con = duckdb.connect(str(gudang), read_only=True)
    try:
        return con.execute(sql).fetchone()
    finally:
        con.close()


def muat_dua_kali_tidak_dobel():
    with tempfile.TemporaryDirectory() as d:
        g, n = Path(d) / "g.duckdb", []
        for _ in range(2):
            p = subprocess.run([sys.executable, str(AKAR / "ingest" / "muat_prakiraan.py"), "--gudang", str(g), "--folder", str(CONTOH)],
                               capture_output=True, text=True)
            assert p.returncode == 0, "muat_prakiraan.py gagal: " + (p.stderr.strip().splitlines() or ["tanpa pesan"])[-1]
            n.append(satu("SELECT count(*) FROM raw_cuaca.prakiraan", g)[0])
        assert n[0] == n[1] > 0, f"Muatan pertama {n[0]} baris, muatan kedua jadi {n[1]}."


def prakiraan_lama_tetap_tersimpan():
    n, unik = satu("SELECT count(*), count(DISTINCT (adm4, tanggal)) FROM marts.fct_prakiraan_harian")
    assert n > unik, "Satu hari seharusnya punya beberapa prakiraan: dibuat lusa sebelumnya, kemarin, dan hari itu. Jangan ditimpa."


def penanda_minus_999_dibuang():
    n, kecil = satu("SELECT count(*), min(suhu_maks) FROM marts.fct_aktual_harian")
    assert n > 0 and kecil > 0, f"Suhu terendah {kecil}. Nilai -999 berarti belum ada data, bukan suhu."


def grain_penilaian():
    n, unik = satu("SELECT count(*), count(DISTINCT (adm4, diambil, tanggal)) FROM marts.mart_penilaian")
    assert n == unik and n > 0, f"mart_penilaian berisi {n} baris untuk {unik} prakiraan."


def patokan_tidak_mengintip():
    # Patokan harus memakai hari SEBELUM prakiraan dibuat, karena hari itu yang sudah diketahui saat memutuskan.
    n = satu("""SELECT count(*) FROM marts.mart_penilaian p JOIN marts.fct_aktual_harian k ON k.adm4 = p.adm4 AND k.tanggal = p.diambil - 1
                WHERE abs(p.suhu_patokan - k.suhu_maks) > 0.001""")[0]
    assert n == 0, f"{n} baris patokannya bukan cuaca sehari sebelum prakiraan dibuat."


def ketepatan_cocok_dihitung_ulang():
    n = satu("""SELECT count(*) FROM marts.mart_ketepatan k JOIN (SELECT hari_ke_depan, count(*) AS n, avg(abs(suhu_prakiraan - suhu_aktual)) AS m
                FROM marts.mart_penilaian GROUP BY 1) h USING (hari_ke_depan) WHERE k.jumlah <> h.n OR abs(k.suhu_meleset_prakiraan - h.m) > 0.001""")[0]
    baris = satu("SELECT count(*) FROM marts.mart_ketepatan")[0]
    assert baris >= 3 and n == 0, "Angka di mart_ketepatan tidak sama dengan hitungan ulang dari mart_penilaian."


def arsip_bolong_terlihat():
    n = satu("""SELECT count(*) FROM (SELECT DISTINCT tanggal, adm4 FROM marts.mart_arsip_bolong) b
                WHERE NOT EXISTS (SELECT 1 FROM raw_cuaca.prakiraan p WHERE p.adm4 = b.adm4 AND p.diambil::DATE = b.tanggal)""")[0]
    hari = satu("SELECT date_diff('day', min(diambil::DATE), max(diambil::DATE)) + 1 - count(DISTINCT diambil) FROM raw_cuaca.prakiraan")[0]
    tercatat = satu("SELECT count(DISTINCT tanggal) FROM marts.mart_arsip_bolong")[0]
    assert tercatat >= hari and n == satu("SELECT count(*) FROM marts.mart_arsip_bolong")[0], f"Ada {hari} hari tanpa arsip, yang tercatat {tercatat}."


def laporan_ada():
    f = AKAR / "laporan" / "LAPORAN.md"
    isi = f.read_text(encoding="utf-8") if f.exists() else ""
    assert "BMKG" in isi and "NASA" in isi, "laporan/LAPORAN.md belum ada atau belum menyebut kedua sumbernya."


CEK = [muat_dua_kali_tidak_dobel, prakiraan_lama_tetap_tersimpan, penanda_minus_999_dibuang, grain_penilaian,
       patokan_tidak_mengintip, ketepatan_cocok_dihitung_ulang, arsip_bolong_terlihat, laporan_ada]


def main():
    lulus = 0
    for c in CEK:
        nama = c.__name__.replace("_", " ")
        try:
            c()
            lulus += 1
            print(f"LULUS  {nama}")
        except AssertionError as e:
            print(f"BELUM  {nama}\n       {e}")
        except (duckdb.Error, TypeError) as e:
            print(f"BELUM  {nama}\n       {str(e).splitlines()[0]}")
    print(f"\n{lulus} dari {len(CEK)} cek lulus.")
    return lulus == len(CEK)


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
