@echo off

cd /d "C:\Users\Z BOOK\Videos\bedar-agent"

:: --- ENVIRONMENT VARIABLES ---
:: Saari keys Windows me setx se permanently set hain (yahan NAHI rakhte!)

:: --- LAUNCH BACKGROUND SERVICES ---

echo [+] Starting Bedar Autonomous Security System...

start /B python whatsapp_bridge.py

start /B ngrok http 5000

start /B python worker.py

start /B streamlit run app.py

echo [+] All Bedar modules initialized successfully! Access dashboard at http://localhost:8501

exit