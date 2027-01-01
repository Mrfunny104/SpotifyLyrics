@echo off
REM Spotify Lyrics Widget - Setup Helper
REM Run this batch file to install backend dependencies

echo.
echo =====================================
echo SPOTIFY LYRICS WIDGET - QUICK SETUP
echo =====================================
echo.
echo Installing Python dependencies...
echo.

python -m pip install --upgrade requests beautifulsoup4 syncedlyrics winrt-runtime winrt-Windows.Foundation winrt-Windows.Foundation.Collections winrt-Windows.Media.Control

echo.
echo =====================================
echo Dependency install complete.
echo =====================================
echo.
echo Next steps:
echo 1. Optional: Add your Genius token in @Resources\spotify_config.json
echo 2. Open Rainmeter
echo 3. Click "Manage"
echo 4. Find "SpotifyLyrics" in the list
echo 5. Click "Load"
echo 6. Start playing music in Spotify desktop or web player
echo.
pause
