# Satu pintu untuk semua langkah. Sama di laptop, Codespaces, GitHub Actions, dan Airflow.
PY ?= python
export GUDANG ?= $(abspath warehouse.duckdb)
export DBT_PROFILES_DIR := $(abspath dbt_cuaca)
export DO_NOT_TRACK := 1

.PHONY: arsip ingest contoh dbt laporan semua semua-contoh uji cek bersih

arsip:           ## simpan prakiraan hari ini dari BMKG ke data/prakiraan/. Yang terlewat tidak bisa diambil lagi
	$(PY) ingest/arsip_prakiraan.py --folder data/prakiraan

# Tahap 3: tambahkan baris `ingest/ambil_aktual.py` di `ingest`, dan di `contoh` dengan `--berkas data/contoh/aktual.json`.
ingest:          ## muat arsip prakiraan
	$(PY) ingest/muat_prakiraan.py --gudang $(GUDANG) --folder data/prakiraan

contoh:          ## muat data REKAAN 21 hari dari repo, tanpa internet
	$(PY) ingest/muat_prakiraan.py --gudang $(GUDANG) --folder data/contoh/prakiraan

dbt:             ## seed, model, dan tes
	cd dbt_cuaca && dbt build

laporan:         ## tulis laporan/LAPORAN.md dan grafiknya
	$(PY) laporan/buat_laporan.py --gudang $(GUDANG)

# Sesudah Tahap 5, tambahkan `laporan` di `semua`, dan di bawah `semua-contoh`:
#	$(PY) laporan/buat_laporan.py --gudang $(GUDANG) --rekaan
semua: arsip ingest dbt
semua-contoh: contoh dbt

uji:             ## tes Python untuk skrip ingest
	$(PY) -m pytest -q tests

cek:             ## cek mandiri: mana syarat proyek yang sudah lulus
	$(PY) cek.py

bersih:
	rm -f $(GUDANG) $(GUDANG).wal
