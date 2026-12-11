@echo off
setlocal EnableExtensions
rem ===========================================================================
rem  Assistente de DFD - sobe API (8001) e interface (8501) para a demonstracao.
rem  Configuracao do TCC: Groq gera, Gemini revisa, BGE-M3 + BM25 (hibrido).
rem
rem  Ambientes Python procurados, nesta ordem (defina DFD_PY_BACKEND /
rem  DFD_PY_FRONTEND para escolher outro):
rem    backend : backend\.venv  ->  ..\..\dfd-assistido\dfd-assistido\backend\.venv  ->  .venv
rem    frontend: frontend\.venv ->  ..\..\dfd-assistido\dfd-assistido\frontend\.venv ->  .venv
rem  Nao exibe nem grava chaves de API.
rem ===========================================================================
set "RAIZ=%~dp0"
set "LEGADO=%RAIZ%..\..\dfd-assistido\dfd-assistido"
set PYTHONUTF8=1
set PYTHONIOENCODING=utf-8

if not defined DFD_PY_BACKEND (
  if exist "%RAIZ%backend\.venv\Scripts\python.exe" (set "DFD_PY_BACKEND=%RAIZ%backend\.venv\Scripts\python.exe") else (
  if exist "%LEGADO%\backend\.venv\Scripts\python.exe" (set "DFD_PY_BACKEND=%LEGADO%\backend\.venv\Scripts\python.exe") else (
  if exist "%RAIZ%.venv\Scripts\python.exe" (set "DFD_PY_BACKEND=%RAIZ%.venv\Scripts\python.exe")))
)
if not defined DFD_PY_FRONTEND (
  if exist "%RAIZ%frontend\.venv\Scripts\python.exe" (set "DFD_PY_FRONTEND=%RAIZ%frontend\.venv\Scripts\python.exe") else (
  if exist "%LEGADO%\frontend\.venv\Scripts\python.exe" (set "DFD_PY_FRONTEND=%LEGADO%\frontend\.venv\Scripts\python.exe") else (
  if exist "%RAIZ%.venv\Scripts\python.exe" (set "DFD_PY_FRONTEND=%RAIZ%.venv\Scripts\python.exe")))
)
if not defined DFD_PY_BACKEND (echo [ERRO] Nenhum Python do backend encontrado. Veja COMPILAR.md, passo A.2. & pause & exit /b 1)
if not defined DFD_PY_FRONTEND (echo [ERRO] Nenhum Python do frontend encontrado. Veja COMPILAR.md, passo A.3. & pause & exit /b 1)
if not exist "%RAIZ%.env" (echo [ERRO] Falta o arquivo .env na pasta do projeto. Copie .env.example para .env e preencha as chaves. & pause & exit /b 1)

echo Backend : %DFD_PY_BACKEND%
echo Frontend: %DFD_PY_FRONTEND%
echo.
echo === 1/4 Conferindo variaveis e bibliotecas ===
cd /d "%RAIZ%backend"
"%DFD_PY_BACKEND%" -m scripts.verificar_ambiente --rapido
if errorlevel 1 (echo. & echo Corrija os erros acima no .env e rode de novo. & pause & exit /b 1)

echo.
echo === 2/4 Base normativa ===
if exist "%RAIZ%backend\db\indice.npz" (
  echo Indice ja existe; o seed so confere usuarios e normas.
) else (
  echo Primeira execucao: indexacao do corpus oficial com o BGE-M3, cerca de 10 minutos.
)
"%DFD_PY_BACKEND%" -m scripts.seed
if errorlevel 1 (echo [ERRO] O seed falhou; veja a mensagem acima. & pause & exit /b 1)

echo.
echo === 3/4 Subindo a API em http://localhost:8001 (janela "DFD - API") ===
start "DFD - API" cmd /k ""%DFD_PY_BACKEND%" -m uvicorn app.main:app --host 127.0.0.1 --port 8001"
echo Aguardando a API (carrega o BGE-M3; ate 3 minutos)...
powershell -NoProfile -Command "$fim=(Get-Date).AddMinutes(3); while((Get-Date) -lt $fim){ try { $r=Invoke-RestMethod http://127.0.0.1:8001/saude -TimeoutSec 5; if($r.pendencias.Count){ Write-Host 'Pendencias:' ($r.pendencias -join '; ') }; Write-Host ('API no ar - embeddings: ' + $r.embeddings.gerador + ' | indice: ' + $r.indice.trechos + ' trechos | LLM: ' + $r.provedor_llm + ' | revisao: ' + $r.provedor_correcao); exit 0 } catch { Start-Sleep 3 } }; exit 1"
if errorlevel 1 (echo [ERRO] A API nao respondeu. Veja a janela "DFD - API". & pause & exit /b 1)

echo.
echo === 4/4 Subindo a interface em http://localhost:8501 (janela "DFD - Interface") ===
cd /d "%RAIZ%frontend"
start "DFD - Interface" cmd /k "set API_URL=http://127.0.0.1:8001&& "%DFD_PY_FRONTEND%" -m streamlit run app.py --server.port 8501 --server.headless true --browser.gatherUsageStats false"
powershell -NoProfile -Command "$fim=(Get-Date).AddMinutes(2); while((Get-Date) -lt $fim){ try { Invoke-WebRequest http://127.0.0.1:8501 -UseBasicParsing -TimeoutSec 5 | Out-Null; exit 0 } catch { Start-Sleep 2 } }; exit 1"
start "" http://localhost:8501

echo.
echo Sistema no ar: http://localhost:8501
echo   Demandante: demandante@orgao.gov.br / demandante123
echo   Gestor    : gestor@orgao.gov.br / gestor123
echo Para encerrar, feche as janelas "DFD - API" e "DFD - Interface".
pause
