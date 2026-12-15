@echo off
setlocal EnableExtensions DisableDelayedExpansion
set "ERRORLEVEL="
set "v="
for %%V in (1.0.0 1.1.0 1.2.0 1.3.0 invalid) do if "%~1"=="%%V" set "v=%%V"
if not defined v goto setup
if not "%~2"=="" goto setup
set "folder=Evidence %v%"
mkdir "%folder%" || goto setup
>"%folder%\input.txt" (echo decide %v%) || goto setup

dotnet Client/bin/Debug/net10.0/Client.dll decide "%v%" 1>"%folder%\stdout.json" 2>"%folder%\stderr.txt"
set "rc=%ERRORLEVEL%"
set "result=%rc%"
set "decision="
if "%rc%"=="0" set "decision=found"
if "%rc%"=="1" set "decision=absent"
if "%rc%"=="4" set "decision=inconclusive"
if "%rc%"=="2" set "decision=failed"

if not defined decision goto mismatch
ver >nul
>"%folder%\expected.json" (echo {"version":"%v%","decision":"%decision%"}) || goto setup
fc.exe /b "%folder%\stdout.json" "%folder%\expected.json" >nul
if errorlevel 1 goto mismatch
goto save

:mismatch
set "decision=failed"
set "result=2"

:save
ver >nul
>"%folder%\summary.txt" (echo version=%v% decision=%decision% client=%rc% script=%result%) || goto setup
type "%folder%\summary.txt"
exit /b %result%

:setup
echo failed - check the version and choose a fresh writable folder 1>&2
exit /b 2
