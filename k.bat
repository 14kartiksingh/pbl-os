@echo off
setlocal enabledelayedexpansion

set "spinner=-\/"
set cycles=8
set count=0

<nul set /p="Processing "

:spin
for %%A in (%spinner%) do (
    set /a count+=1
    <nul set /p="%%A"
    ping 127.0.0.1 -n 2 >nul >nul
    <nul set /p=""   :: Backspace (removes the previous spinner)
    if !count! geq %cycles% goto done
)
goto spin

:done
echo Processed!
pause
