@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo Instaliram potrebne biblioteke (samo prvi put traje duze)...
python -m pip install -r requirements.txt --quiet
echo.
echo Pokrecem Hladnu mapu Podgorice. Browser ce se otvoriti sam.
echo Za gasenje zatvori ovaj prozor.
python -m streamlit run Danas.py
pause
