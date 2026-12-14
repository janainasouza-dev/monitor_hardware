@echo off
chcp 65001 >nul
echo ===== Gerando MonitorHardware.exe =====
py -m pip install pyinstaller psutil wmi
py -m PyInstaller --onefile --windowed --uac-admin ^
  --icon=icone.ico --add-data "icone.ico;." ^
  --hidden-import=wmi --name MonitorHardware monitor_hardware.py
echo.
echo Pronto! O programa esta em: dist\MonitorHardware.exe
pause
