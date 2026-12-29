@echo off
cd /d "%~dp0"
if not exist "src\run_all.py" (
  echo Please extract the zip first, then open run.bat from the extracted folder.
  pause
  exit /b 1
)
if not exist ".env" (
  copy ".env.example" ".env" >nul
  echo Notepad is opening. Add your two keys, save, then close Notepad.
  notepad ".env"
)
where python >nul 2>nul
if errorlevel 1 (
  py src\run_all.py
) else (
  python src\run_all.py
)
echo.
pause
