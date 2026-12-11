@echo off
python "%~dp0scripts\instalar.py" %*
if errorlevel 1 echo A instalacao nao foi concluida.
pause
