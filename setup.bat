@echo off
REM Spotify Lyrics Widget - Setup Helper
REM Run this batch file to set up your Spotify credentials

echo.
echo =====================================
echo SPOTIFY LYRICS WIDGET - SETUP
echo =====================================
echo.
echo Installing Python dependencies...
echo.

python -m pip install requests beautifulsoup4

echo.
echo =====================================
echo Running credential setup wizard...
echo =====================================
echo.

python "%~dp0setup_credentials.py"

echo.
echo =====================================
echo Setup complete!
echo =====================================
echo.
echo Next steps:
echo 1. Open Rainmeter
echo 2. Click "Manage"
echo 3. Find "SpotifyLyrics" in the list
echo 4. Click "Load"
echo 5. Start playing music in Spotify!
echo.
pause
