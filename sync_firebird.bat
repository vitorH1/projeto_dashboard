@echo off
echo ========================================
echo    SINCRONIZAÇÃO FIREBIRD
echo    Dashboard Cartório
echo ========================================
echo.

REM Verificar se ambiente virtual existe
if not exist "venv\Scripts\activate.bat" (
    echo [ERRO] Ambiente virtual não encontrado!
    echo Execute 'install.bat' primeiro.
    pause
    exit /b 1
)

REM Ativar ambiente virtual
echo [1/2] Ativando ambiente virtual...
call venv\Scripts\activate

REM Executar sincronização
echo [2/2] Iniciando sincronização com Firebird...
echo.
echo [INFO] Conectando ao banco Firebird...
echo [INFO] Isso pode levar alguns minutos dependendo do volume de dados...
echo.

python manage.py sync_firebird

if %errorlevel% equ 0 (
    echo.
    echo ========================================
    echo   SINCRONIZAÇÃO CONCLUÍDA COM SUCESSO!
    echo ========================================
) else (
    echo.
    echo ========================================
    echo     ERRO NA SINCRONIZAÇÃO
    echo   Verifique as configurações do Firebird
    echo ========================================
)

echo.
echo Pressione qualquer tecla para continuar...
pause >nul
