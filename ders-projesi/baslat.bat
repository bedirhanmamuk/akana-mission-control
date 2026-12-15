@echo off
rem AKANA Yer Istasyonu ders projesi - cift tiklayin
cd /d "%~dp0"
python -m pip install -q -r requirements.txt
python -m streamlit run uygulama.py
pause
