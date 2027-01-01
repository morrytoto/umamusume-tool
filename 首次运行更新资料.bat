@echo off
chcp 65001 >nul
cd /d "%~dp0"
set PYTHONUTF8=1
where python >nul 2>nul
if errorlevel 1 (
  echo 找不到 Python。請先安裝 Python 3.10 或更新版本，並勾選「加入 PATH」。
  echo 安裝完成後重新執行本檔。
  pause
  exit /b 1
)
echo ============================================
echo  賽馬娘工具 - 首次更新資料與圖片
echo ============================================
python gametora_data\更新总库.py
if errorlevel 1 goto fail
python gametora_data\_gen_relation.py
if errorlevel 1 goto fail
python gametora_data\_download_assets.py
if errorlevel 1 goto fail
python _gen_thumbs.py
if errorlevel 1 goto fail
python _build_steps.py full
if errorlevel 1 goto fail
python _selfcheck.py --first-run
if errorlevel 1 goto fail
echo.
echo 首次更新完成！之後請執行「启动.bat」開啟工具。
pause
exit /b 0
:fail
echo.
echo 更新失敗或資料不完整。請確認網路後重新執行本檔，已下載的資料會自動跳過。
pause
exit /b 1
