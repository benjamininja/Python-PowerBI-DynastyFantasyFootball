@echo off
rem The owner's monthly upload of the two Fantrax files (#1182): double-click this, or a shortcut to it.
setlocal
if not exist "%~dp0..\.venv\Scripts\python.exe" (
    echo [error] this checkout has no .venv: notebooks\README.md has the commands that make it.
    goto :end
)
"%~dp0..\.venv\Scripts\python.exe" "%~dp0upload_hand_load.py" %*
:end
echo.
pause
