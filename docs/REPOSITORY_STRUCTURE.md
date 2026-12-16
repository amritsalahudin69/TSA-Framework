# Struktur Repository TSA Framework v1.7.5

Dokumen ini menjelaskan organisasi source code tanpa mengubah kontrak TSA yang LOCKED.

## Direktori utama

| Lokasi | Peran |
|---|---|
| `tsa/` | Kode Python TSA CLI, state, session, knowledge, validation, adapter, dan MCP. |
| `tests/` | Pengujian paket CLI/Core. |
| `tools/` | Pemeriksa kontrak dan kesehatan repository. |
| `skills/tsaframework/` | **Paket skill mandiri** untuk agent, termasuk snapshot dokumen kontrak yang diperlukan skill. |
| `docs/` | Arsitektur, keputusan, roadmap, status, instalasi, dan panduan pengguna. |
| `docs/guides/` | Panduan penggunaan berbahasa Indonesia yang sebelumnya berada di root. |
| `docs/pipeline/` | Catatan audit dan kesenjangan pipeline. |
| `runtime/` | Kontrak lifecycle dan mode TSA (LOCKED). |
| `prompt/` | Pemilih prompt serta Mode 0–4 (LOCKED). |
| `.github/workflows/` | CI lintas-platform. |
| `examples/` | Contoh yang ada di source; **jangan menganggap semuanya layak distribusi**. |
| `# Sprint 0...9.md` | Dokumen arsitektur dan prinsip Sprint otoritatif (LOCKED). |
| `last! AI CONTRACT.md` | Sumber otoritatif 50 AI Agreements (LOCKED). |

## Mengapa dokumen terlihat ganda?

Dokumen Sprint, runtime, prompt dan AI Contract di root memiliki salinan di `skills/tsaframework/`. Ini adalah **batas paket**, bukan duplikat tak sengaja: paket skill harus dapat dipasang terpisah dari source CLI. Jangan menghapus atau memindahkan salinannya tanpa mengubah validator, manifest, dan mekanisme packaging serta membuktikan kompatibilitasnya.

## Mulai dari mana?

- Fitur dan referensi CLI: [`../README.md`](../README.md).
- Instalasi resmi kandidat: [`INSTALLATION_1.7.5.md`](INSTALLATION_1.7.5.md).
- Panduan instalasi Indonesia: [`guides/PANDUAN_INSTALASI_ID.md`](guides/PANDUAN_INSTALASI_ID.md).
- Kolaborasi Copilot/Codex: [`guides/PANDUAN_KOLABORASI_AGENT.md`](guides/PANDUAN_KOLABORASI_AGENT.md).
- Arsitektur: [`ARCHITECTURE.md`](ARCHITECTURE.md).
- Kontrak sumber: `# Sprint 0...9.md` dan `last! AI CONTRACT.md` di root.

## Tata kelola perapian

Perubahan paket ini hanya memindahkan dua panduan lepas, membuang cache Python yang dapat dibuat ulang, dan menambahkan indeks struktur. Seluruh dokumen LOCKED dan implementasi CLI dipertahankan byte-for-byte. ZIP ini adalah hasil reorganisasi lokal, **bukan commit/push/release**.
