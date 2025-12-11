@echo off
echo Starting Maze War Client...
echo.
set /p PLAYER_NAME="Enter your player name (or press Enter for random): "
if "%PLAYER_NAME%"=="" (
    python main_client.py
) else (
    python main_client.py %PLAYER_NAME%
)
pause
