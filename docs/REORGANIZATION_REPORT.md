# Laporan Perapian Struktur — v1.7.5

## Perubahan

- `cara install bahasa` → `docs/guides/PANDUAN_INSTALASI_ID.md`.
- `cara menggunakan.md` → `docs/guides/PANDUAN_KOLABORASI_AGENT.md`.
- Buang `__pycache__/` dan `.pyc` dari arsip distribusi source.
- Tambah `docs/REPOSITORY_STRUCTURE.md` untuk memetakan source vs skill.

## Sengaja dipertahankan

- Semua Sprint 0–9, 50 Agreements, runtime, prompt, dan nama/path dokumen otoritatif.
- Salinan kontrak di `skills/tsaframework/` karena paket skill memiliki validator dan kebutuhan distribusi sendiri.
- Kode `tsa/`, `tools/`, `tests/`, konfigurasi CI, `pyproject.toml`, dan contoh asli.

## Catatan

Panduan Indonesia adalah sumber bantuan tambahan; README root tetap merupakan panduan utama. File lama berupa panduan lepas tidak direferensikan oleh source lain pada arsip yang diberikan. Tidak ada perubahan versi, migrasi storage, atau publikasi ke GitHub.
