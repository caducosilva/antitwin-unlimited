@echo off
title AntiTwin Unlimited - Carlos Eduardo
color 0A

echo =================================================================
echo        ANTITWIN UNLIMITED - DESDUPLICADOR SEM LIMITES
echo        Autor: Carlos Eduardo | Licenca MIT
echo =================================================================
echo.
set /p TARGET_FOLDER="Digite ou arraste a pasta que deseja desduplicar: "

set TARGET_FOLDER=%TARGET_FOLDER:"=%

if not exist "%TARGET_FOLDER%" (
    echo.
    echo ERRO: A pasta informada nao existe!
    pause
    exit /b
)

echo.
echo Escolha o modo de execucao:
echo [1] Apenas Simular e Listar (Modo de Prévia - Nao apaga nada)
echo [2] APAGAR TODOS OS DUPLICADOS DE UMA SO VEZ (Ilimitado)
echo.
set /p OPTION="Opcao (1 ou 2): "

if "%OPTION%"=="2" (
    echo.
    echo Executando exclusao de todos os duplicados em: "%TARGET_FOLDER%"
    python -u "%~dp0main.py" "%TARGET_FOLDER%" --deletar
) else (
    echo.
    echo Executando simulacao em: "%TARGET_FOLDER%"
    python -u "%~dp0main.py" "%TARGET_FOLDER%"
)

echo.
echo =================================================================
echo Processo concluido!
pause
