@echo off
setlocal

cd /d "%~dp0"

echo [1/2] Building executable with PyInstaller...
python -m PyInstaller --onefile --name DungeonCrawler src/game_engine/__main__.py
if errorlevel 1 (
  echo Build failed.
  exit /b 1
)

echo [2/2] Done. Executable is at dist\DungeonCrawler.exe
