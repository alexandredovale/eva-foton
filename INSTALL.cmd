@echo off
python "%~dp0scripts\install.py" %*
if errorlevel 1 echo Installation did not complete.
pause
