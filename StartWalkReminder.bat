@echo off
start cmd /k "venv\Scripts\activate && python app.py"
timeout /t 2
start cmd /k "venv\Scripts\activate && python tracker.py"