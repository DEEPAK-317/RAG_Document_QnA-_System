@echo off
echo ============================================
echo    RAG Chat App - Setup Script
echo ============================================
echo.

echo [1/3] Creating virtual environment...
python -m venv venv
call venv\Scripts\activate.bat

echo [2/3] Installing dependencies...
pip install -r requirements.txt

echo [3/3] Setup complete!
echo.
echo ============================================
echo  IMPORTANT: Add your Mistral API key in .env
echo  Then run: venv\Scripts\activate ^& uvicorn app:app --reload
echo ============================================
pause
