# SusunLarpwal: Rencanakan SLCM War Kamu!

SusunLarpwal adalah aplikasi CLI/TUI alternatif dari SusunJadwal untuk menyusun jadwal mata kuliah mahasiswa Universitas Indonesia (UI) yang terintegrasi dengan sistem baru Student Life Cycle Management (SLCM) UI.

> DISCLAIMER: Aplikasi ini (SusunLarpwal) adalah proyek pribadi mahasiswa dan tidak terafiliasi dengan RISTEK Fasilkom UI. SusunJadwal adalah properti dari RISTEK Fasilkom UI. 

## Fitur

- Sepenuhnya offline (kecuali untuk retrieving jadwal).
- Lightweight (CLI/TUI based).
- Antarmuka yang mudah digunakan.

## Cara menjalankan

Requirements: Python (3.14+ disarankan)

1. Clone repositori ini.
2. Navigasi ke direktori proyek dan buat virtual environment:

    **Untuk Windows:**

    ```powershell
    python -m venv env
    ```

    **Untuk Unix/Linux atau MacOS:**

    ```bash
    python3 -m venv env
    ```

3. Aktifkan virtual environment:

    **Untuk Windows:**

    ```powershell
    env\Scripts\activate
    ```

    **Untuk Unix/Linux atau MacOS:**

    ```bash
    source env/bin/activate
    ```

4. Install dependencies yang diperlukan:

    ```bash
    pip install -r requirements.txt
    ```

5. Download jadwal terbaru (Save As) dari halaman jadwal [https://slcm.ui.ac.id/akademik/schedule/class](https://slcm.ui.ac.id/akademik/schedule/class) sebagai file HTML (complete), letakkan file tersebut sebagai `inputs/schedule.html`. Pastikan bahasa di website SLCM diatur ke bahasa Indonesia.

6. Buat file `inputs/choices.txt` dan masukkan pilihan mata kuliah yang diinginkan, sesuai nama yang ditampilkan di halaman SLCM. Contoh:

    ```
    DAA B
    JarKom B
    Functional Prog.
    RPL A
    Sistem Tertanam
    ```

7. Jalankan aplikasi.

    ```bash
    python main.py
    ```

8. Enjoy!