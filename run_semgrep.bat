@echo off
cd /d "%~dp0"
echo Executando análise estática com Semgrep...
semgrep --config=regras_seguranca.yaml app_vulneravel.py

echo.
echo Salvando resultado em JSON...
semgrep --config=regras_seguranca.yaml app_vulneravel.py --json > semgrep_results.json

echo Arquivo gerado: semgrep_results.json
echo.
pause
