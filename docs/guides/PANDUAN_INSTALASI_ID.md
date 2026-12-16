## **1. Instalasi di Windows (PowerShell)**

Pastikan Python 3.10+ dan Git sudah terpasang, serta akun GitHub kamu memiliki akses ke repository privat.

```
# Clone source TSA
git clone --branch tsa-v1.7.5-ci git@github.com:amritsalahudin69/TSA-Framework.git

cd TSA-Framework

# Buat virtual environment khusus TSA
py -m venv "$env:USERPROFILE\.tsa\venv"

# Install TSA CLI
& "$env:USERPROFILE\.tsa\venv\Scripts\python.exe" -m pip install .
```

Verifikasi:

```
& "$env:USERPROFILE\.tsa\venv\Scripts\tsa.exe" --help
& "$env:USERPROFILE\.tsa\venv\Scripts\tsa.exe" version
& "$env:USERPROFILE\.tsa\venv\Scripts\tsa.exe" doctor
```

Jika ingin menjalankan `tsa` langsung dari terminal mana saja, tambahkan folder berikut ke **User PATH**:

```
%USERPROFILE%\.tsa\venv\Scripts
```

Buka terminal baru, lalu coba:

```
tsa version
tsa doctor
```

**Penting:** karena TSA sebelumnya sudah terinstal di Windows kamu, tidak perlu instal ulang jika `tsa version` sudah menampilkan `1.7.5`.

## **2. Instalasi Ubuntu WSL, Linux, dan macOS**

Jalankan di terminal masing-masing OS. Python harus terinstal di OS tersebut, bukan menggunakan Python Windows.

```
git clone --branch tsa-v1.7.5-ci \
  git@github.com:amritsalahudin69/TSA-Framework.git

cd TSA-Framework

python3 -m venv ~/.tsa/venv
~/.tsa/venv/bin/python -m pip install .

~/.tsa/venv/bin/tsa version
~/.tsa/venv/bin/tsa doctor
```

Untuk dapat menggunakan `tsa` dari direktori mana pun:

```
echo 'export PATH="$HOME/.tsa/venv/bin:$PATH"' >> ~/.bashrc
source ~/.bashrc

tsa --help
```

Pada macOS dengan Zsh, gunakan `~/.zshrc` sebagai pengganti `~/.bashrc`.

Perintah ini menggunakan virtual environment terisolasi, sehingga dependency TSA tidak dicampur dengan dependency proyek yang kamu kerjakan.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://packaging.python.org\&sz=32)

Python Packaging User Guide+1



## **3. Cara menggunakan TSA pada proyek**

Setelah `tsa` tersedia, masuk ke direktori proyek yang ingin dikelola.

```
cd /path/to/my-project

tsa init
tsa status
```

Kemudian lihat perintah yang tersedia:

```
tsa session --help
tsa task --help
tsa brainstorm --help
tsa project --help
tsa knowledge --help
tsa context --help
tsa handoff --help
tsa validate --help
tsa agent --help
```

Contoh alur penggunaan TSA:

1. **Inisialisasi** — `tsa init` membuat identitas proyek dan state `.tsa/`.
2. **Brainstorm** — gunakan `tsa brainstorm` untuk mengelola ide, evaluasi, dan keputusan.
3. **Pre-production** — gunakan `tsa project plan` dan `tsa project scaffold` untuk menyiapkan fondasi sesuai kebutuhan.
4. **Context & handoff** — gunakan `tsa context prepare` dan `tsa handoff` untuk menjaga kontinuitas antar-sesi.
5. **Knowledge & testing** — gunakan `tsa knowledge`, `tsa impact analyze`, dan `tsa validate` untuk pembelajaran serta pengujian terarah.

Untuk perintah yang membutuhkan argumen seperti ID, file, atau task, gunakan `--help` agar sintaks tepat sesuai versi yang terinstal.

## **4. Instalasi skill Copilot**

**CLI dan skill adalah dua komponen berbeda.** CLI sudah bisa digunakan melalui terminal. Supaya Copilot otomatis memahami kapan perlu memakai TSA, paket `tsaframework` juga harus terpasang.

Pada komputer Windows kamu, lokasi skill aktif yang sebelumnya berhasil diuji adalah:

```
C:\Users\HWI-ADMIN\.copilot\skills\tsaframework
```

Jika skill lama sudah aktif dan laporan P5 menyatakan versinya 1.7.5, tidak perlu memasangnya ulang.

Untuk pengguna baru, gunakan paket `tsaframework-1.7.5.zip` yang telah dibangun dan ikuti `INSTALLATION_1.7.5.md` untuk lokasi instalasi agent masing-masing.

## **5. Status ketersediaan**

| Platform           | Status menurut laporan |
| ------------------ | ---------------------- |
| Windows PowerShell | PASS                   |
| Git Bash           | PASS                   |
| Ubuntu WSL         | PASS                   |
| Linux container    | PASS                   |
| macOS              | Belum terverifikasi    |

**Catatan:** Karena GitHub Release belum terbit, instalasi saat ini dilakukan dari source branch privat, bukan melalui tautan unduhan release resmi. Kamu dan anggota tim harus memiliki akses GitHub SSH yang sesuai.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://docs.github.com\&sz=32)

GitHub Docs



**Untuk komputer Windows kamu yang sekarang, langkah paling sederhana cukup jalankan&#x20;**`tsa version`**&#x20;dan&#x20;**`tsa doctor`**.** Jika keduanya berhasil, TSA sudah terpasang dan siap digunakan tanpa clone atau install ulang.