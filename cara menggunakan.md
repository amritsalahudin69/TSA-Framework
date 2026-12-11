Cara menggunakan TSA bersama AI agent sebenarnya sederhana: **buka terminal di folder proyek, jalankan Copilot atau Codex dari folder tersebut, lalu minta agent bekerja menggunakan TSA.**

Kamu **tidak perlu membuka aplikasi TSA tersendiri**. TSA adalah CLI yang menjadi pengelola konteks, keputusan, pekerjaan, dan pengetahuan di belakang agent.

Saya sudah mencocokkan alur berikut dengan README pada ZIP TSA v1.7.5 yang kamu kirim.

## **1. Gambaran cara kerjanya**

**Kamu**

Memberikan tujuan atau ide proyek

**Copilot CLI**

Agent A

**Codex CLI**

Agent B

**TSA CLI**

Context · Task · Session · Brainstorm · Validation · Handoff

**State proyek&#x20;**`.tsa/`**&#x20;dan Shared Knowledge**

Artinya Copilot dan Codex dapat mengakses data TSA yang sama. Namun jangan menjalankan dua agent untuk mengedit file yang sama secara bersamaan tanpa pembagian tugas yang jelas.

## **2. Contoh praktik dari awal di Windows**

Misalnya kamu mau membangun aplikasi inventory di `D:\Projects\InventoryApp`.

### **Langkah A — Buka PowerShell**

```
mkdir D:\Projects\InventoryApp
cd D:\Projects\InventoryApp
tsa version
tsa init
tsa status
```

`tsa init` cukup sekali per proyek. Jika proyek sudah menggunakan TSA, cukup `tsa status`.

### **Langkah B — Buka Copilot**

Masih dari direktori yang sama:

```
copilot
```

Berikan instruksi ini kepada Copilot:

Gunakan skill `tsaframework` dan CLI `tsa` yang sudah terpasang.

Kita akan membangun sistem Inventory Management dalam proyek ini.

Mulai dengan TSA Mode 3 untuk brainstorming dan perancangan awal. Periksa kondisi proyek, siapkan session dan task TSA, lalu bantu saya mengevaluasi kebutuhan, alternatif arsitektur, database, risiko, dan pipeline implementasi.

Jangan langsung menulis kode production sebelum keputusan brainstorming disepakati.

Gunakan Read Less, Think More. Simpan hasil dan keputusan dalam state proyek TSA agar dapat dilanjutkan di sesi agent berikutnya.

Copilot kemudian seharusnya memeriksa TSA, menggunakan perintah session/task yang relevan, dan menjalankan proses brainstorming.

**Catatan:** instruksi ini mengarahkan agent menggunakan TSA, tetapi pemanggilan CLI otomatis tetap perlu diperiksa pada aktivitas agent. Jangan menganggap seluruh instruksi pasti dijalankan hanya karena skill terpasang.

## **3. Setelah brainstorming disepakati**

Misalnya kamu sudah memutuskan sistem menggunakan backend Python, PostgreSQL, dan frontend React.

Instruksikan:

Keputusan arsitektur sudah disepakati.

Lanjutkan menggunakan TSA untuk mencatat keputusan, membuat production plan, dan menghasilkan fondasi proyek yang sesuai.

Buat AGENTS.md, dokumentasi arsitektur, alur kerja, roadmap, serta ERD berdasarkan data model yang sudah disetujui.

Jalankan preview/dry-run terlebih dahulu, lalu buat hanya artefak yang diperlukan. Jangan menimpa file existing tanpa pemeriksaan.

Setelah selesai, simpan checkpoint dan handoff pada TSA.

Pada tahap ini TSA dapat memanfaatkan perintah `tsa brainstorm`, `tsa project plan`, dan `tsa project scaffold`.

## **4. Jika besok ingin melanjutkan dengan Copilot**

Tidak perlu mengulang ceritanya dari awal.

Buka terminal:

```
cd D:\Projects\InventoryApp
tsa status
copilot
```

Lalu instruksikan:

Gunakan TSA Framework untuk melanjutkan pekerjaan proyek ini.

Baca project state, session, task, keputusan, konteks relevan, dan handoff terakhir melalui TSA CLI.

Jangan mengulang brainstorming yang sudah disepakati atau membaca seluruh repository tanpa kebutuhan.

Periksa perubahan terbaru, lalu lanjutkan dari pekerjaan yang masih outstanding.

Inilah fungsi utama TSA: **kontinuitas pekerjaan tanpa harus selalu bergantung pada chat sebelumnya.**

## **5. Jika ingin berganti dari Copilot ke Codex**

### **Contoh handoff lintas-agent**

**Copilot — Session A**

Menyimpan task, keputusan, evidence, dan handoff.

**TSA — Persistent State**

Data proyek tetap tersimpan meskipun Copilot ditutup.

**Codex — Session B**

Membaca context dan handoff, lalu melanjutkan pekerjaan.

Sebelum keluar dari Copilot, minta:

Selesaikan checkpoint TSA untuk task aktif. Perbarui status pekerjaan, file terdampak, keputusan, hasil pengujian, dan blocker. Buat handoff yang valid agar pekerjaan dapat dilanjutkan oleh Codex. Jangan membuat keputusan baru di luar scope.

Kemudian keluar dari Copilot, tetap di folder proyek yang sama, dan jalankan:

```
codex
```

Instruksikan Codex:

Lanjutkan proyek ini menggunakan TSA CLI.

Periksa `tsa status`, lalu ambil task, session, context dan handoff terakhir dari state proyek.

Gunakan hasil pekerjaan Copilot sebelumnya sebagai konteks, tetapi validasi kembali kondisi source aktual dan revisi state.

Mulai sesi baru bila diperlukan, lanjutkan task yang belum selesai, dan pertahankan seluruh keputusan yang sudah disetujui.

Jangan memulai proyek dari nol. Terapkan Read Less, Think More dan targeted testing.

Keduanya harus bekerja pada direktori proyek atau state TSA yang benar-benar sama. Memiliki CLI TSA terinstal di dua komputer **tidak otomatis membuat state proyek tersinkronisasi**.

## **6. Perintah TSA yang paling sering kamu gunakan**

| Perintah                                      | Kegunaan                    |
| --------------------------------------------- | --------------------------- |
| `tsa version`                                 | Cek versi                   |
| `tsa doctor`                                  | Cek kondisi instalasi       |
| `tsa init`                                    | Inisialisasi proyek         |
| `tsa status`                                  | Lihat kondisi proyek        |
| `tsa session list`                            | Lihat sesi                  |
| `tsa task show TASK_ID`                       | Lihat pekerjaan             |
| `tsa context prepare --task TASK_ID --mode 2` | Siapkan konteks             |
| `tsa brainstorm list`                         | Lihat brainstorming         |
| `tsa project plan --help`                     | Lihat sintaks perencanaan   |
| `tsa knowledge search --help`                 | Lihat pencarian pengetahuan |
| `tsa impact analyze --help`                   | Lihat analisis dampak       |
| `tsa validate plan --help`                    | Lihat pemilihan pengujian   |
| `tsa handoff create --help`                   | Lihat pembuatan handoff     |

Untuk kerja harian, sebagian besar perintah ini dapat dijalankan oleh agent. Kamu cukup memberikan tujuan, meninjau keputusan penting, dan mengecek hasilnya.

## **7. Pola operasional yang paling saya sarankan**

**Pertama kali memulai proyek**

```
cd D:\Projects\InventoryApp
tsa init
copilot
```

**Melanjutkan pekerjaan**

```
cd D:\Projects\InventoryApp
copilot
```

**Mengganti agent**

```
cd D:\Projects\InventoryApp
codex
```

**Jawaban singkatnya: kamu cukup membuka satu terminal di direktori proyek, kemudian menjalankan Copilot atau Codex.** TSA bertindak sebagai sistem kerja bersama, bukan aplikasi yang perlu kamu buka secara terpisah.

Satu syarat teknis penting: agent harus memang diarahkan untuk menggunakan `tsa`, dan setiap pergantian sesi harus menyimpan state/handoff yang benar. Itu yang memastikan kemampuan kolaborasinya benar-benar terpakai, bukan hanya tersedia sebagai fitur.