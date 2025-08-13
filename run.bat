@echo off
echo ========================================
echo     DASHBOARD CARTÓRIO - EXECUÇÃO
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
echo [1/3] Ativando ambiente virtual...
call venv\Scripts\activate

REM Verificar migrações pendentes
echo [2/3] Verificando banco de dados...
python manage.py showmigrations --plan | find "[ ]" >nul
if %errorlevel% equ 0 (
    echo [!] Migrações pendentes detectadas
    echo Executando migrações...
    python manage.py migrate
)

REM Executar servidor
echo [3/3] Iniciando servidor...
echo.
echo ========================================
echo   DASHBOARD CARTÓRIO INICIADO
echo   Acesse: http://localhost:8000
echo   Pressione Ctrl+C para parar
echo ========================================
echo.

python manage.py runserver

echo.
echo Servidor encerrado.
pause
