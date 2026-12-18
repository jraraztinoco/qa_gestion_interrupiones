@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0src"
set PORT=5055
set PY=py
%PY% --version >nul 2>&1 || set PY=python
%PY% --version >nul 2>&1 || (echo No se encontro Python. Instalelo y vuelva a ejecutar este archivo. & pause & exit /b 1)
%PY% -c "import flask" >nul 2>&1 || %PY% -m pip install flask
echo.
echo SIGIE en http://127.0.0.1:%PORT%/  ^(panel: /panel^). Cierre esta ventana o Ctrl+C para detener.
start "" http://127.0.0.1:%PORT%/
%PY% app.py
pause
