@echo off
chcp 65001 >nul
cd /d "%~dp0"
if not exist "gametora_data\characters.json" (
  echo 尚未完成首次資料更新，請先執行「首次运行更新资料.bat」。
  pause
  exit /b 1
)
where pythonw >nul 2>nul
if %errorlevel%==0 (
  start "" pythonw "%~dp0_serve.py" 8472 open
) else (
  start "" /min python "%~dp0_serve.py" 8472 open
)
