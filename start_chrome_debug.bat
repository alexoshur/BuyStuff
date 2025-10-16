@echo off
echo Starting Chrome with debug port enabled...
echo This will allow the BuyStuff application to connect to existing Chrome instances.
echo.

REM Try to find Chrome executable
set CHROME_PATH=""
if exist "C:\Program Files\Google\Chrome\Application\chrome.exe" (
    set CHROME_PATH="C:\Program Files\Google\Chrome\Application\chrome.exe"
) else if exist "C:\Program Files (x86)\Google\Chrome\Application\chrome.exe" (
    set CHROME_PATH="C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"
) else if exist "%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe" (
    set CHROME_PATH="%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"
) else (
    echo Chrome executable not found!
    echo Please install Google Chrome or update the paths in this script.
    pause
    exit /b 1
)

echo Found Chrome at: %CHROME_PATH%
echo Starting Chrome with debug port 9222...
echo.

REM Start Chrome with debug port
%CHROME_PATH% --remote-debugging-port=9222 --user-data-dir=C:\temp\chrome_debug --no-first-run --no-default-browser-check

echo.
echo Chrome started with debug port enabled.
echo You can now run the BuyStuff application.
pause
