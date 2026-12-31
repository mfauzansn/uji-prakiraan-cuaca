"""Tes ingest dengan data kecil buatan sendiri. Tidak butuh internet."""
import json
import sys
from pathlib import Path

import duckdb

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ingest"))
import ambil_aktual  # noqa: E402
import arsip_prakiraan as arsip  # noqa: E402
import muat_prakiraan  # noqa: E402


def isi(adm4, suhu=30):
    jam = [{"local_datetime": f"2026-12-31 {j}:00:00", "t": suhu, "weather_desc": "Berawan"} for j in ("11", "14")]
    return {"lokasi": {"adm4": adm4}, "data": [{"cuaca": [jam]}]}


def tulis(folder, tanggal, adm4, suhu=30):
    (folder / tanggal).mkdir(parents=True, exist_ok=True)
    (folder / tanggal / f"{adm4}.json").write_text(json.dumps(isi(adm4, suhu)))


def test_muat_dua_kali_tidak_dobel(tmp_path):
    tulis(tmp_path / "a", "2026-12-30", "x")
    tulis(tmp_path / "a", "2026-12-31", "x")
    g = tmp_path / "g.duckdb"
    assert muat_prakiraan.muat(g, tmp_path / "a") == (4, 2)  # hari yang sama diprakirakan dua kali, dan keduanya disimpan
    assert muat_prakiraan.muat(g, tmp_path / "a") == (4, 2)


def test_arsip_yang_sudah_ada_tidak_ditimpa(tmp_path, monkeypatch):
    monkeypatch.setattr(arsip, "daftar", lambda: [{"adm4": "x", "kota": "X"}])
    monkeypatch.setattr(arsip.time, "sleep", lambda _: None)
    monkeypatch.setattr(arsip, "panggil", lambda adm4: isi(adm4, 30))
    assert arsip.arsipkan(tmp_path, "2026-12-31") == (1, [])
    monkeypatch.setattr(arsip, "panggil", lambda adm4: isi(adm4, 35))
    assert arsip.arsipkan(tmp_path, "2026-12-31") == (0, [])
    assert json.loads((tmp_path / "2026-12-31" / "x.json").read_text()) == isi("x", 30)


def test_satu_lokasi_gagal_yang_lain_tetap_tersimpan(tmp_path, monkeypatch):
    def panggil(adm4):
        if adm4 == "x":
            raise ValueError("prakiraan kosong")
        return isi(adm4)
    monkeypatch.setattr(arsip, "daftar", lambda: [{"adm4": "x", "kota": "X"}, {"adm4": "y", "kota": "Y"}])
    monkeypatch.setattr(arsip.time, "sleep", lambda _: None)
    monkeypatch.setattr(arsip, "panggil", panggil)
    baru, gagal = arsip.arsipkan(tmp_path, "2026-12-31")
    assert baru == 1 and gagal == ["X (ValueError)"] and (tmp_path / "2026-12-31" / "y.json").exists()


def test_aktual_yang_terlambat_mengganti_penanda(tmp_path):
    g = tmp_path / "g.duckdb"
    assert ambil_aktual.simpan(g, {"x": {"T2M_MAX": {"20261231": -999.0}, "PRECTOTCORR": {"20261231": -999.0}}}) == 0
    assert ambil_aktual.simpan(g, {"x": {"T2M_MAX": {"20261231": 31.2}, "PRECTOTCORR": {"20261231": 4.0}}}) == 1
    con = duckdb.connect(str(g), read_only=True)
    assert con.execute("SELECT t2m_max, prectotcorr FROM raw_cuaca.aktual").fetchall() == [(31.2, 4.0)]
