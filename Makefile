# Satu pintu untuk semua langkah. Sama di laptop, Codespaces, GitHub Actions, dan Airflow.
PY ?= python
export GUDANG ?= $(abspath warehouse.duckdb)
export DBT_PROFILES_DIR := $(abspath dbt_cuaca)
export DO_NOT_TRACK := 1

.PHONY: arsip ingest contoh dbt laporan semua semua-contoh uji cek bersih

arsip:           ## simpan prakiraan hari ini dari BMKG ke data/prakiraan/. Yang terlewat tidak bisa diambil lagi
	$(PY) ingest/arsip_prakiraan.py --folder data/prakiraan

ingest:          ## muat arsip prakiraan, lalu ambil cuaca yang benar-benar terjadi
	$(PY) ingest/muat_prakiraan.py --gudang $(GUDANG) --folder data/prakiraan
	$(PY) ingest/ambil_aktual.py --gudang $(GUDANG)

contoh:          ## muat data REKAAN 21 hari dari repo, tanpa internet
	$(PY) ingest/muat_prakiraan.py --gudang $(GUDANG) --folder data/contoh/prakiraan
	$(PY) ingest/ambil_aktual.py --gudang $(GUDANG) --berkas data/contoh/aktual.json

dbt:             ## seed, model, dan tes
	cd dbt_cuaca && dbt build

laporan:         ## tulis laporan/LAPORAN.md dan grafiknya
	$(PY) laporan/buat_laporan.py --gudang $(GUDANG)

semua: arsip ingest dbt laporan
semua-contoh: contoh dbt
	$(PY) laporan/buat_laporan.py --gudang $(GUDANG) --rekaan

uji:             ## tes Python untuk skrip ingest
	$(PY) -m pytest -q tests

cek:             ## cek mandiri: mana syarat proyek yang sudah lulus
	$(PY) cek.py

bersih:
	rm -f $(GUDANG) $(GUDANG).wal
