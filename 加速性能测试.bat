@echo off
cd /d "%~dp0"
env\Scripts\python -u core.py --graph && env\Scripts\python report.py
pause

