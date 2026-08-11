# SusunLarpwal: Rencanakan SLCM War Kamu!

SusunLarpwal adalah aplikasi CLI/TUI interaktif untuk menyusun jadwal mata kuliah mahasiswa Universitas Indonesia (UI) yang terintegrasi dengan sistem Student Life Cycle Management (SLCM) UI.

![Screenshot](assets/screenshot.png)

> **DISCLAIMER**: Aplikasi ini (SusunLarpwal) adalah proyek pribadi mahasiswa dan tidak terafiliasi dengan RISTEK Fasilkom UI. SusunJadwal adalah properti dari RISTEK Fasilkom UI.

---

## 🌟 Fitur Utama

- **Sepenuhnya Offline**: Menggunakan file HTML SLCM yang diunduh secara lokal tanpa perlu koneksi internet saat menyusun jadwal.
- **TUI Interaktif (Point & Click)**:
  - **Tampilan Split-Screen (75% / 25%)**: Daftar seluruh kelas di sebelah kiri dan *sidebar* ringkasan jadwal terpilih di sebelah kanan.
  - **Kemudahan Seleksi**: Memilih/membatalkan kelas cukup dengan mengklik *checkbox* `[  ]` / `[✓]` atau menekan `Space`/`Enter`.
  - **Filter Pencarian Cepat**: Cari mata kuliah, kode MK, atau nama dosen secara instan.
  - **Deteksi Error Non-Destruktif**: Menampilkan peringatan real-time untuk jadwal bentrok, mata kuliah duplikat, atau SKS melebihi batas (maks 24 SKS). Membatalkan pilihan kelas bermasalah langsung menghapus error secara otomatis.
  - **Pratinjau Grid 2D**: Menampilkan visualisasi jadwal mingguan dalam grid 2D yang rapi.
  - **Penyimpanan Jadwal**: Menyimpan jadwal terpilih ke format JSON di folder `saves/` serta memperbarui file `inputs/choices.txt`.
- **Mode Berbasis File (`choices.txt`)**: Menyusun jadwal secara cepat menggunakan daftar teks pilihan kelas.
- **Navigasi Intuitif**: Dukungan tombol **Escape (`Esc`)** untuk kembali dari modal maupun menu interaktif.

---

## 🚀 Instalasi & Persiapan

**Requirements**: Python (3.10+ disarankan)

### Cara Praktis (Menggunakan Launcher Script)

Anda dapat langsung menjalankan aplikasi menggunakan script launcher. Script ini secara otomatis akan membuat virtual environment (`env`), menginstall seluruh modul dari `requirements.txt` jika belum ada, dan menjalankan aplikasi:

- **Windows**:
  Cukup *double-click* file `run.bat` atau jalankan lewat Terminal / CMD / PowerShell:
  ```cmd
  run.bat
  ```

- **Linux / MacOS**:
  Jalankan di Terminal:
  ```bash
  chmod +x run
  ./run
  ```

---

### Cara Manual

1. **Clone repositori ini**:
   ```bash
   git clone https://github.com/nathanaeru/susun-larpwal.git
   cd susun-larpwal
   ```

2. **Buat virtual environment**:
   - **Windows:**
     ```powershell
     python -m venv env
     ```
   - **Unix/Linux / MacOS:**
     ```bash
     python3 -m venv env
     ```

3. **Aktifkan virtual environment**:
   - **Windows:**
     ```powershell
     env\Scripts\activate
     ```
   - **Unix/Linux / MacOS:**
     ```bash
     source env/bin/activate
     ```

4. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

5. **Unduh File Jadwal SLCM**:
   - Buka halaman jadwal SLCM UI: [https://slcm.ui.ac.id/akademik/schedule/class](https://slcm.ui.ac.id/akademik/schedule/class)
   - Pastikan bahasa website SLCM diatur ke **Bahasa Indonesia**.
   - Simpan halaman masing-masing bagian (Save As / `Ctrl + S`) sebagai file **HTML (Complete)**.
   - Letakkan file tersebut di direktori `inputs/`:
     - `inputs/kelas-internal.html`
     - `inputs/kelas-bersama.html`
     - `inputs/kelas-eksternal.html`

---

## 📖 Cara Pemakaian

Jalankan aplikasi menggunakan **Launcher Script**:
- **Windows**: `run.bat`
- **Linux / MacOS**: `./run`

Atau jika menggunakan environment yang sudah diaktifkan secara manual:
```bash
python main.py
```

Setelah aplikasi berjalan, Anda akan disambut oleh Menu Utama:

### 1. Susun Jadwal Interaktif / Point & Click TUI (`Menu 1`)
Membuka antarmuka TUI interaktif *split-screen*:
- **Pencarian**: Ketik pada kotak pencarian di bagian atas untuk menyaring kelas berdasarkan nama MK, kode, atau dosen.
- **Memilih Kelas**: Double klik pada baris/checkbox kelas atau tekan `Space`/`Enter`.
- **Sidebar Right (25%)**:
  - Memantau total SKS real-time (`Total SKS: X / 24 SKS`).
  - Menampilkan daftar kelas yang dipilih.
  - Menampilkan panel peringatan error jika ada duplikasi mata kuliah, SKS melebihi batas, atau bentrok waktu.
- **Tombol Aksi**:
  - `👁 Lihat Jadwal`: Membuka modal pratinjau grid 2D jadwal kuliah mingguan.
  - `💾 Simpan Jadwal`: Menyimpan jadwal ke folder `saves/schedule_YYYYMMDD_HHMMSS.json` dan memperbarui `inputs/choices.txt`.
  - `📂 Buka Saved JSON`: Membuka modal pemilihan file JSON yang telah disimpan di folder `saves/` untuk dimuat & dilihat langsung.
  - `🎨 Palet Warna`: Memilih tema warna TUI.
  - `🔙 Kembali ke Menu`: Kembali ke menu utama (bisa juga menekan tombol `Esc`).

### 2. Susun Jadwal dari File Input (`choices.txt` / `.json`) (`Menu 2`)
Menyusun jadwal berdasarkan daftar nama kelas yang ditulis manual di `inputs/choices.txt` atau dari file `.json` hasil simpanan sebelumnya.
Contoh isi `inputs/choices.txt`:
```text
DAA B
JarKom B
Functional Prog.
RPL A
Sistem Tertanam
```

### 3. Lihat Seluruh Jadwal Matkul (`Menu 3`)
Menampilkan seluruh daftar kelas dan mata kuliah yang berhasil diparse dan digabungkan dari file HTML SLCM (`kelas-internal.html`, `kelas-bersama.html`, `kelas-eksternal.html`) dalam bentuk tabel Rich. Tekan tombol apa saja atau `Esc` untuk kembali.


### 4. Pengaturan & Tema (`Menu 4`)
Mengatur konfigurasi aplikasi yang tersimpan secara permanen pada `settings.json`:
- **Path Relatif & Absolut**: Mengatur lokasi file masukan HTML (`kelas-internal.html`, `kelas-bersama.html`, `kelas-eksternal.html`), file `choices.txt`, dan folder keluaran (`saves/`). Mendukung path relatif maupun absolut di Windows dan Unix-like OS.
- **Palet Warna TUI (Textual Theme)**: Memilih tema warna TUI interaktif (pilihan tema: `catppuccin-macchiato`, `catppuccin-mocha`, `dracula`, `nord`, `tokyo-night`, `monokai`, `gruvbox`, `textual-dark`, `textual-light`).
- **Persistensi Konfigurasi**: Seluruh perubahan konfigurasi otomatis tersimpan ke file `settings.json` di direktori utama.



---

## ⌨️ Kontrol Navigasi TUI

| Tombol | Aksi |
| :--- | :--- |
| **Esc** | Kembali ke menu sebelumnya / Tutup modal / Keluar dari TUI |
| **Klik Mouse** | Memilih kelas pada tabel atau menekan tombol di sidebar |
| **Arrow Keys** | Navigasi baris tabel |
| **Space / Enter** | Toggle centang kelas yang dipilih |
| **Ctrl + S** | Simpan jadwal saat ini |
| **Ctrl + O** | Buka/muat file JSON tersimpan |
| **Ctrl + V** | Lihat pratinjau grid 2D jadwal |
| **Ctrl + T** | Ganti tema palet warna |

---

## 📄 Lisensi

Lisensi GNU GPL v3. Bebas digunakan dan dikembangkan untuk membantu mahasiswa UI dalam perencanaan *war* KRS SLCM!