@echo off
setlocal
chcp 65001 >nul
pushd "%~dp0"
echo Run this program after the Q3 simulator interface is ready.
where py >nul 2>&1
if errorlevel 1 goto use_python
py -3 run_q3.py %*
goto finished
:use_python
python run_q3.py %*
:finished
set "q3_exit_code=%errorlevel%"
echo.
echo Program exit code: %q3_exit_code%
pause
popd
exit /b %q3_exit_code%
