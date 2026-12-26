@echo off
setlocal
pushd "%~dp0" || exit /b 2
py -3 -I -B -c "import sys; sys.exit(sys.version_info < (3, 10))" >nul 2>&1
if not errorlevel 1 (
    py -3 -I -B -X utf8 check.py
    goto done
)
python -I -B -c "import sys; sys.exit(sys.version_info < (3, 10))" >nul 2>&1
if errorlevel 1 (
    echo Python 3.10+ required. Please check Python and try again.
    popd
    pause
    exit /b 2
)
python -I -B -X utf8 check.py
:done
set "result=%errorlevel%"
popd
pause
exit /b %result%
