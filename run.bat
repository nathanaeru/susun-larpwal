@echo off
setlocal enabledelayedexpansion

cd /d "%~dp0"

if not exist "env\Scripts\activate.bat" (
    echo Virtual environment 'env' tidak ditemukan. Membuat virtual environment baru...
    python -m venv env
    if errorlevel 1 (
        echo [ERROR] Gagal membuat virtual environment. Pastikan Python 3 sudah terinstall dan ada di PATH.
        pause
        exit /b 1
    )
    echo Virtual environment berhasil dibuat.
)

call env\Scripts\activate.bat

python -c "import textual" >nul 2>&1
if errorlevel 1 (
    echo Menginstall modul dari requirements.txt...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo [ERROR] Gagal menginstall modul dari requirements.txt.
        pause
        exit /b 1
    )
)

python main.py
