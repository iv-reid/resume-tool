@echo off
REM Installation script for iv-cvgen on Windows

echo Installing iv-cvgen...
echo ==================================================
echo.

REM Check Python version
python --version
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH
    exit /b 1
)

echo.
echo Installing package...
pip install -e .

if %errorlevel% equ 0 (
    echo.
    echo Installation completed successfully!
    echo.
    echo You can now use 'iv-cvgen' from anywhere:
    echo   iv-cvgen --help
    echo   iv-cvgen generate-resume --llm-provider cursor
    echo   iv-cvgen viewer
    echo.
) else (
    echo.
    echo ERROR: Installation failed. Please check the error messages above.
    exit /b 1
)
