"""Tes ingest dengan data kecil buatan sendiri. Tidak butuh internet. Tambahkan tesmu di Tahap 2 dan 3."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ingest"))
import arsip_prakiraan as arsip  # noqa: E402


def isi(adm4, suhu=30):
    jam = [{"local_datetime": f"2026-12-31 {j}:00:00", "t": suhu, "weather_desc": "Berawan"} for j in ("11", "14")]
    return {"lokasi": {"adm4": adm4}, "data": [{"cuaca": [jam]}]}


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


# Tahap 2: muat arsip dua kali tidak dobel, dan prakiraan lama untuk hari yang sama tetap tersimpan.
# Tahap 3: hari yang tadinya -999 terganti sesudah datanya terbit.
