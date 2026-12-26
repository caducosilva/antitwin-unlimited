@echo off
chcp 65001 >nul
title AntiTwin Unlimited
setlocal
echo.
echo   AntiTwin Unlimited
echo   Encontra arquivos duplicados. So apaga se voce confirmar.
echo.
set "PASTA=%~1"
if not defined PASTA set /p "PASTA=Arraste a pasta para ca e tecle Enter: "
set "PASTA=%PASTA:"=%"
if not exist "%PASTA%\" (
  echo A pasta nao existe.
  pause
  exit /b 1
)
echo.
python "%~dp0scripts\antitwin_unlimited.py" "%PASTA%"
set "CODIGO=%errorlevel%"
if not "%CODIGO%"=="0" (
  pause
  exit /b %CODIGO%
)
echo.
set "OK="
set /p "OK=Apagar as copias agora? Digite APAGAR para confirmar: "
if /i "%OK%"=="APAGAR" python "%~dp0scripts\antitwin_unlimited.py" "%PASTA%" --deletar
set "CODIGO=%errorlevel%"
pause
exit /b %CODIGO%
