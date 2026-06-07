@echo off
:: ===========================================================================
::  Game Optimizer — launcher
::
::  WHAT THIS FILE DOES (full transparency — see SECURITY.md in the repo):
::    1. Re-launches itself as Administrator (needed to edit system settings).
::    2. Finds your installed Python (the 'py' launcher, or 'python' on PATH).
::    3. Runs app.py, which opens a GUI. NOTHING is changed until YOU click a
::       tweak's APPLY button, and every change has a REVERT button.
::
::  This file makes NO network connections and downloads nothing. It is safe to
::  open and read in Notepad. Windows may warn about it only because it is an
::  unsigned downloaded script, not because it is harmful.
:: ===========================================================================
setlocal

:: ── Self-elevate to Administrator ──────────────────────────────────────────
net session >nul 2>&1
if %errorLevel% neq 0 (
    powershell -Command "Start-Process '%~f0' -Verb RunAs"
    exit /b
)

cd /d "%~dp0"

:: ── Locate a Python interpreter ────────────────────────────────────────────
:: Prefer the Windows 'py' launcher, then fall back to 'python' on PATH.
set "PYTHON="
where py >nul 2>&1 && set "PYTHON=py -3"
if not defined PYTHON (
    where python >nul 2>&1 && set "PYTHON=python"
)

if not defined PYTHON (
    echo.
    echo  ERROR: Python was not found on this system.
    echo  Please install Python 3.10 or newer from https://www.python.org/downloads/
    echo  and make sure "Add python.exe to PATH" is checked during setup.
    echo.
    pause
    exit /b 1
)

:: ── Run the optimizer ──────────────────────────────────────────────────────
%PYTHON% app.py
pause
