@echo off

if not exist .venv (
    python -m venv .venv
)

call .venv\Scripts\activate.bat

python -m pip install --upgrade pip
pip install -r requirements.txt

if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist StemStudio.spec del /q StemStudio.spec

pyinstaller --noconsole --name StemStudio ^
 --collect-all demucs ^
 --collect-all torch ^
 --collect-all torchaudio ^
 --collect-all soundfile ^
 --collect-all numpy ^
 --collect-all huggingface_hub ^
 --collect-all PySide6 ^
 --collect-all yt_dlp ^
 --hidden-import numpy ^
 --hidden-import PySide6 ^
 --hidden-import PySide6.QtCore ^
 --hidden-import PySide6.QtWidgets ^
 --hidden-import PySide6.QtMultimedia ^
 --add-data "ui;ui" ^
 --add-data "core;core" ^
 --add-data "utils;utils" ^
 --add-data "config.py;." ^
 --icon "assets\app.ico" ^
 app.py

echo.
echo ============================================
echo Build terminado.
echo Ejecutable: dist\StemStudio\StemStudio.exe
echo ============================================
pause
