@echo off
echo ========================================
echo   INSTALAÇÃO DASHBOARD CARTÓRIO
echo   Sistema Profissional de Gestão
echo ========================================
echo.

REM Verificar se Python está instalado
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERRO] Python não encontrado! Instale Python 3.8+ primeiro.
    echo Download em: https://python.org/downloads/
    pause
    exit /b 1
)

echo [✓] Python encontrado
echo.

REM Verificar se pip está disponível
pip --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERRO] pip não encontrado!
    pause
    exit /b 1
)

echo [✓] pip encontrado
echo.

REM Criar ambiente virtual
echo [1/6] Criando ambiente virtual...
python -m venv venv
if %errorlevel% neq 0 (
    echo [ERRO] Falha ao criar ambiente virtual
    pause
    exit /b 1
)
echo [✓] Ambiente virtual criado

REM Ativar ambiente virtual
echo [2/6] Ativando ambiente virtual...
call venv\Scripts\activate
if %errorlevel% neq 0 (
    echo [ERRO] Falha ao ativar ambiente virtual
    pause
    exit /b 1
)
echo [✓] Ambiente virtual ativado

REM Instalar dependências
echo [3/6] Instalando dependências...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo [ERRO] Falha ao instalar dependências
    pause
    exit /b 1
)
echo [✓] Dependências instaladas

REM Copiar arquivo de configuração
echo [4/6] Configurando ambiente...
if not exist .env (
    copy .env.example .env
    echo [!] Arquivo .env criado. EDITE as configurações antes de continuar!
    echo [!] Especialmente as configurações do banco de dados.
) else (
    echo [!] Arquivo .env já existe
)
echo [✓] Configuração preparada

REM Executar migrações (com verificação)
echo [5/6] Preparando banco de dados...
echo [!] ATENÇÃO: Configure o PostgreSQL antes de continuar
echo [!] Pressione qualquer tecla após configurar o banco...
pause >nul

python manage.py migrate
if %errorlevel% neq 0 (
    echo [AVISO] Migrações falharam. Verifique as configurações do banco.
    echo [INFO] Execute 'python manage.py migrate' manualmente após configurar.
) else (
    echo [✓] Migrações executadas
)

REM Criar superusuário (opcional)
echo [6/6] Configuração final...
echo.
echo Deseja criar um superusuário agora? (s/n)
set /p create_super=
if /i "%create_super%"=="s" (
    python manage.py createsuperuser
)

echo.
echo ========================================
echo     INSTALAÇÃO CONCLUÍDA!
echo ========================================
echo.
echo Próximos passos:
echo 1. Edite o arquivo .env com suas configurações
echo 2. Configure o PostgreSQL
echo 3. Execute: python manage.py runserver
echo 4. Acesse: http://localhost:8000
echo.
echo Para ativar o ambiente virtual futuramente:
echo   venv\Scripts\activate
echo.
echo Para executar o servidor:
echo   python manage.py runserver
echo.
echo Documentação completa: README.md
echo ========================================

pause
