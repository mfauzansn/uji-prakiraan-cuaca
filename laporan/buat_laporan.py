"""Tulis laporan/LAPORAN.md dan grafiknya dari mart. GitHub menampilkan keduanya langsung, jadi tidak perlu hosting."""
import argparse
from pathlib import Path

import duckdb

FOLDER = Path(__file__).resolve().parent
BULAN = ["", "Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
NAMA = {0: "Hari yang sama", 1: "Besok", 2: "Lusa", 3: "Tiga hari lagi"}


def angka(x, d=1):
    return f"{x:.{d}f}".replace(".", ",")


def tgl(t):
    return f"{t.day} {BULAN[t.month]} {t.year}"


def grafik(baris, judul):
    """baris: [(label, prakiraan, patokan)] dalam derajat."""
    kiri, lebar, atas, blok = 150, 720, 84, 62
    maks = max(max(a, b) for _, a, b in baris) or 1
    tinggi = atas + blok * len(baris) + 8
    isi = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {lebar} {tinggi}" font-family="system-ui, sans-serif" role="img">',
           f"<title>{judul}</title>", f'<rect width="{lebar}" height="{tinggi}" fill="#ffffff"/>',
           f'<text x="16" y="28" font-size="17" font-weight="600" fill="#1b2733">{judul}</text>',
           '<rect x="16" y="44" width="12" height="12" rx="2" fill="#2f6fb0"/><text x="34" y="55" font-size="13" fill="#1b2733">Prakiraan BMKG</text>',
           '<rect x="160" y="44" width="12" height="12" rx="2" fill="#9aa7b3"/><text x="178" y="55" font-size="13" fill="#1b2733">Patokan: sama seperti kemarin</text>']
    for i, (label, a, b) in enumerate(baris):
        y = atas + i * blok
        isi.append(f'<text x="{kiri - 10}" y="{y + 27}" font-size="14" text-anchor="end" fill="#1b2733">{label}</text>')
        for j, (v, warna) in enumerate(((a, "#2f6fb0"), (b, "#9aa7b3"))):
            w = (lebar - kiri - 90) * v / maks
            isi.append(f'<rect x="{kiri}" y="{y + j * 22}" width="{w:.0f}" height="18" rx="3" fill="{warna}"/>'
                       f'<text x="{kiri + w + 8:.0f}" y="{y + j * 22 + 14}" font-size="13" fill="#4a5a68">{angka(v)} °C</text>')
    return "\n".join(isi + ["</svg>"])


def buat(gudang, folder=FOLDER, rekaan=False):
    con = duckdb.connect(str(gudang), read_only=True)
    q = lambda s: con.execute(s).fetchall()  # noqa: E731
    awal, akhir, hari = q("SELECT min(diambil), max(diambil), count(DISTINCT diambil) FROM staging.stg_bmkg__prakiraan")[0]
    hasil = q("""SELECT hari_ke_depan, jumlah, hari, suhu_meleset_prakiraan, suhu_meleset_patokan, hujan_benar_prakiraan,
                 hujan_benar_patokan, bagian_hari_hujan, cukup_data FROM marts.mart_ketepatan ORDER BY 1""")
    bolong = q("SELECT count(DISTINCT tanggal), count(*) FROM marts.mart_arsip_bolong")[0]
    con.close()

    md = ["# Seberapa tepat prakiraan cuaca BMKG?", ""]
    if rekaan:
        md += ["> **DATA REKAAN.** Angka di bawah karangan program untuk mencoba pipeline. Tidak menggambarkan ketepatan BMKG.", ""]
    md += [
          f"Arsip prakiraan {tgl(awal)} sampai {tgl(akhir)}: {hari} hari di enam kota.", ""]
    if not hasil:
        md += ["**Belum ada yang bisa dinilai.** Cuaca yang benar-benar terjadi baru terbit di NASA POWER beberapa hari kemudian. Arsipnya terus bertambah tiap hari."]
    else:
        if not all(r[-1] for r in hasil):
            md += [f"> **Datanya masih sedikit** ({max(r[2] for r in hasil)} hari yang bisa dinilai). Angka di bawah masih mudah berubah, jadi jangan disimpulkan dulu.", ""]
        (folder / "ketepatan.svg").write_text(grafik([(NAMA[r[0]], r[3], r[4]) for r in hasil], ("DATA REKAAN: " if rekaan else "") + "Rata-rata meleset suhu tertinggi"), encoding="utf-8")
        md += ["![Rata-rata meleset suhu tertinggi, prakiraan dibanding patokan](ketepatan.svg)", "",
               "| Prakiraan untuk | Dinilai | Suhu meleset | Patokan meleset | Hujan ditebak benar | Patokan benar |", "|---|--:|--:|--:|--:|--:|"]
        md += [f"| {NAMA[h]} | {n} | {angka(a)} °C | {angka(b)} °C | {100 * c:.0f}% | {100 * d:.0f}% |" for h, n, _, a, b, c, d, _, _ in hasil]
        md += ["", f"Patokannya \"cuaca akan sama seperti kemarin\". Prakiraan baru berguna kalau lebih tepat daripada itu. Hujan turun di {100 * hasil[0][7]:.0f}% hari yang dinilai, "
               "jadi menebak \"hujan\" setiap hari pun sudah benar sebanyak itu."]
    md += ["", "## Yang perlu diketahui sebelum memakai angka ini", "",
           "- Pembandingnya NASA POWER, hasil satelit dan model untuk kotak seluas puluhan kilometer, sedangkan prakiraan BMKG untuk satu kelurahan. Sebagian selisihnya berasal dari beda cara ukur ini.",
           "- Prakiraan BMKG per tiga jam, jadi suhu tertinggi di antara dua jam itu tidak terlihat.",
           f"- Hari yang arsipnya bolong: {bolong[0]}. Lubang ini tidak bisa diisi lagi.", "",
           "Sumber: BMKG (Badan Meteorologi, Klimatologi, dan Geofisika) dan NASA Langley Research Center POWER Project. Diolah."]
    (folder / "LAPORAN.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return hari, len(hasil)


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--gudang", default="warehouse.duckdb")
    a.add_argument("--rekaan", action="store_true", help="beri tanda bahwa datanya rekaan (dipakai make semua-contoh)")
    arg = a.parse_args()
    hari, n = buat(arg.gudang, rekaan=arg.rekaan)
    print(f"laporan/LAPORAN.md ditulis dari {hari} hari arsip" + ("" if n else ", belum ada yang bisa dinilai"))
