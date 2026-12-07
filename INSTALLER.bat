@echo off
chcp 65001 >nul
echo Installation des outils du projet Granville Minecraft...
echo (des fenetres peuvent demander une autorisation : clique sur Oui)
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\installer_pc.ps1"
echo.
echo C est fini. Tu peux fermer cette fenetre.
pause
