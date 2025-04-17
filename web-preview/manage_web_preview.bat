@echo off
REM Batch script to clean, build, and run the web-preview React app
cd /d "%~dp0web-preview"

REM 1. Remove dist folder
if exist dist rmdir /s /q dist

REM 2. Build the project
call npm run build

REM 3. Run the website (Vite preview)
call npm run dev
