@echo off
chcp 65001 >nul
cd /d "%~dp0"
title 公众号文章下载助手

set PY=%LocalAppData%\Programs\Python\Python311\python.exe
if not exist "%PY%" set PY=py -3
if not exist "%PY%" set PY=python

echo.
echo ============================================
echo   公众号文章下载助手 v1.0
echo ============================================
echo Dir: %cd%
echo Python: %PY%
echo.

"%PY%" --version
if errorlevel 1 (
  echo [ERROR] Python not found!
  pause
  exit /b 1
)

echo Starting GUI... log: boot.log
echo.

"%PY%" "%~dp0公众号_run.py"
set EXITCODE=%errorlevel%
echo.
echo Exit code: %EXITCODE%
if not %EXITCODE%==0 echo Check boot.log in this folder.
pause
