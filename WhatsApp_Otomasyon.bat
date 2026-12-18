@echo off
title 🚀 WhatsApp Otomasyon - Süper Akıllı Sürüm
color 0a
cls
echo ============================================
echo        🟢 WhatsApp Otomasyon Baslatiliyor...
echo ============================================
echo.

:: 1️⃣ Python kontrolü
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python yüklü degil veya PATH'e ekli degil.
    echo 💡 Lütfen https://www.python.org/downloads adresinden indirip kur.
    echo 🔁 Kurulumdan sonra bu dosyayi tekrar calistir.
    echo.
    pause
    exit /b
)

:: 2️⃣ Gerekli kütüphaneleri kontrol et
echo 🧩 Gerekli Python kutuphaneleri kontrol ediliyor...
python - <<END
import importlib, subprocess, sys

packages = ["selenium", "webdriver-manager", "chromedriver-autoinstaller"]
for pkg in packages:
    try:
        importlib.import_module(pkg)
    except ImportError:
        print(f"📦 {pkg} eksik, yukleniyor...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", pkg])
print("✅ Tum kutuphaneler yuklendi.")
END

echo.

:: 3️⃣ Chrome sürümünü bul
echo 🔍 Google Chrome surumu kontrol ediliyor...
set "CHROME_VER="

for /f "tokens=2 delims==" %%a in ('wmic datafile where name^="C:\\\\Program Files\\\\Google\\\\Chrome\\\\Application\\\\chrome.exe" get Version /value 2^>nul') do set "CHROME_VER=%%a"
if "%CHROME_VER%"=="" (
    for /f "tokens=2 delims==" %%a in ('wmic datafile where name^="C:\\\\Program Files (x86)\\\\Google\\\\Chrome\\\\Application\\\\chrome.exe" get Version /value 2^>nul') do set "CHROME_VER=%%a"
)
if "%CHROME_VER%"=="" (
    for /f "tokens=2 delims==" %%a in ('wmic datafile where name^="C:\\\\Users\\\\%USERNAME%\\\\AppData\\\\Local\\\\Google\\\\Chrome\\\\Application\\\\chrome.exe" get Version /value 2^>nul') do set "CHROME_VER=%%a"
)

if "%CHROME_VER%"=="" (
    echo ❌ Chrome bulunamadi. Lutfen Google Chrome kurulu mu kontrol et.
    pause
    exit /b
)
echo ✅ Tespit edilen Chrome surumu: %CHROME_VER%
echo.

:: 4️⃣ Dogru klasore gec
cd /d "%~dp0"

:: 5️⃣ Python scripti calistir
echo 🚀 WhatsApp otomasyon baslatiliyor...
python whatsapp_auto.py

:: 6️⃣ Cikis
echo.
echo ✅ Tum islemler tamamlandi.
echo 🔚 Pencereyi kapatmak icin bir tusa basin.
pause >nul
exit
