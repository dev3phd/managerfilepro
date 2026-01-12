@echo off
title Yunzhi Software Builder
color 0b

echo ==========================================================
echo    YUNZHI SOFTWARE BUILDER (AUTO-PILOT)
echo ==========================================================
echo.
echo Script ini akan mengubah 'sortir_gui.py' menjadi file .EXE
echo dan hanya akan mengambil file yang diperlukan saja.
echo.
echo Pastikan internet aktif untuk mengunduh PyInstaller...
echo.
pause

:: 1. Instal PyInstaller (Alat pembungkus)
echo.
echo [1/4] Menginstal/Update PyInstaller...
pip install pyinstaller --upgrade
if %errorlevel% neq 0 (
    echo.
    echo [ERROR] Gagal menginstal PyInstaller. Pastikan Python sudah terinstal dan masuk ke PATH.
    pause
    exit
)

:: 2. Bersihkan sisa build lama agar bersih
echo.
echo [2/4] Membersihkan folder build lama...
if exist "build" rmdir /s /q "build"
if exist "dist" rmdir /s /q "dist"
if exist "*.spec" del /q "*.spec"

:: 3. Proses Pembuatan EXE
echo.
echo [3/4] Sedang membungkus 'sortir_gui.py' menjadi EXE...
echo       Mohon tunggu, proses ini memakan waktu beberapa saat...
:: --noconsole : Menghilangkan layar hitam CMD saat aplikasi dibuka
:: --onefile   : Menjadikan satu file .exe tunggal (tidak berantakan)
:: --clean     : Membersihkan cache kompilasi
pyinstaller --noconsole --onefile --clean --name "Yunzhi_Manager_Pro" "sortir_gui.py"

if %errorlevel% neq 0 (
    echo.
    echo [ERROR] Gagal membuat EXE. Periksa kode Python Anda.
    pause
    exit
)

:: 4. Finishing (Menyiapkan folder hasil)
echo.
echo [4/4] Menyiapkan folder hasil (Output)...

:: Cek apakah config.json ada, lalu copy ke sebelah exe
if exist "config.json" (
    copy "config.json" "dist\config.json" >nul
    echo       + Config.json berhasil disalin.
) else (
    echo       [WARNING] config.json tidak ditemukan! Aplikasi mungkin butuh file ini.
)

:: Buka folder hasil
echo.
echo ==========================================================
echo    SELESAI! APLIKASI ANDA SUDAH JADI.
echo ==========================================================
echo.
echo Lokasi file: Folder 'dist'
echo Silakan pindahkan folder 'dist' atau isinya ke mana saja.
echo.
explorer "dist"
pause