# SusunLarpwal: Rencanakan SLCM War Kamu!

SusunLarpwal adalah aplikasi CLI/TUI alternatif dari SusunJadwal untuk menyusun jadwal mata kuliah mahasiswa Universitas Indonesia (UI) yang terintegrasi dengan sistem baru Student Life Cycle Management (SLCM) UI.

> DISCLAIMER: SusunJadwal adalah properti dari RISTEK Fasilkom UI. Aplikasi ini adalah proyek pribadi mahasiswa dan tidak terafiliasi dengan RISTEK Fasilkom UI.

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

5. Jalankan aplikasi.

    ```python
    python main.py
    ```

6. Enjoy!