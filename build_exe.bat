@echo off
echo Compilando GestorPDF.exe...
python -m PyInstaller --noconfirm --clean --onefile --windowed --name "GestorPDF" --icon="icon.ico" --add-data "icon.ico;." separar.py
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo Error al compilar el ejecutable. Asegurate de tener PyInstaller instalado:
    echo     pip install pyinstaller
    pause
    exit /b 1
)
echo.
echo Listo! El ejecutable se genero en: dist\GestorPDF.exe
pause
