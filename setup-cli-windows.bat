@echo off
setlocal enabledelayedexpansion

echo ============================================
echo  Claude Code CLI - Windows Setup Script
echo ============================================
echo.

:: Check if claude is already installed
where claude >nul 2>&1
if %errorlevel% equ 0 (
    echo Claude Code is already installed:
    claude --version
    echo.
    echo Nothing to do. Exiting.
    goto :end
)

echo Claude Code CLI not found. Attempting installation...
echo.

:: -----------------------------------------------
:: Method 1: WinGet (preferred, avoids SSL issues)
:: -----------------------------------------------
echo [1/3] Trying WinGet installation...
where winget >nul 2>&1
if %errorlevel% equ 0 (
    echo WinGet found. Installing Claude Code...
    winget install Anthropic.ClaudeCode --accept-source-agreements --accept-package-agreements
    if !errorlevel! equ 0 (
        echo.
        echo WinGet installation completed.
        goto :verify
    ) else (
        echo WinGet installation failed. Trying next method...
        echo.
    )
) else (
    echo WinGet not available. Trying next method...
    echo.
)

:: -----------------------------------------------
:: Method 2: PowerShell install script
:: -----------------------------------------------
echo [2/3] Trying PowerShell installation...
where powershell >nul 2>&1
if %errorlevel% equ 0 (
    echo Running PowerShell installer...
    powershell -NoProfile -ExecutionPolicy Bypass -Command "[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; irm https://claude.ai/install.ps1 | iex"
    if !errorlevel! equ 0 (
        echo.
        echo PowerShell installation completed.
        goto :verify
    ) else (
        echo PowerShell installation failed. Trying next method...
        echo.
    )
) else (
    echo PowerShell not available. Trying next method...
    echo.
)

:: -----------------------------------------------
:: Method 3: curl with --ssl-no-revoke flag
:: -----------------------------------------------
echo [3/3] Trying curl installation (with SSL fix)...
where curl >nul 2>&1
if %errorlevel% equ 0 (
    echo Downloading installer with SSL revocation check disabled...
    curl --ssl-no-revoke -fsSL https://claude.ai/install.cmd -o "%TEMP%\claude-install.cmd"
    if !errorlevel! equ 0 (
        echo Running installer...
        call "%TEMP%\claude-install.cmd"
        del "%TEMP%\claude-install.cmd" >nul 2>&1
        echo.
        echo Curl installation completed.
        goto :verify
    ) else (
        echo Curl download failed.
        echo.
    )
) else (
    echo Curl not available.
    echo.
)

echo ============================================
echo  All installation methods failed.
echo ============================================
echo.
echo Please try manually:
echo   1. Open https://claude.ai/download in your browser
echo   2. Download the Windows installer
echo   3. Run the downloaded installer
echo.
goto :end

:verify
echo.
echo ============================================
echo  Verifying installation...
echo ============================================
echo.

:: Refresh PATH for current session
set "PATH=%USERPROFILE%\.local\bin;%PATH%"
set "PATH=%LOCALAPPDATA%\Programs\claude-code;%PATH%"

where claude >nul 2>&1
if %errorlevel% equ 0 (
    echo SUCCESS! Claude Code is installed:
    claude --version
    echo.
    echo You can now run: claude
) else (
    echo Claude Code was installed but 'claude' is not in your PATH yet.
    echo.
    echo Please restart your terminal, then run:
    echo   claude --version
    echo.
    echo If it still doesn't work, add this to your PATH:
    echo   %USERPROFILE%\.local\bin
    echo.
    echo To add to PATH permanently, run this in PowerShell:
    echo   [Environment]::SetEnvironmentVariable('PATH', "$env:PATH;$env:USERPROFILE\.local\bin", 'User')
)

:end
echo.
pause
endlocal
