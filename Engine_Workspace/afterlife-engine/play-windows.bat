@echo off
chcp 65001 >nul
title AFTERIMAGE - Windows 流式高性能启动器
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\serve-portable-windows.ps1" -DistDir "%~dp0dist"
pause
