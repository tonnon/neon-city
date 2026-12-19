@echo off
title Neon City v__V__ - instalar
echo Instala a Neon City v__V__ e o pacote de objetos cyberpunk.
echo Feche o servidor e o cliente do jogo antes de continuar.
pause
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0instalar.ps1"
pause
