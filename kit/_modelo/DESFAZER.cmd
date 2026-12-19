@echo off
title Neon City v__V__ - desfazer
echo Volta o cliente, os itens e o mapa para o original.
echo Feche o servidor e o cliente do jogo antes de continuar.
pause
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0desfazer.ps1"
pause
