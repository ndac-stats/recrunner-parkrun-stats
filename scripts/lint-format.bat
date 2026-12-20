
@echo off
setlocal

call :log_heading "Linting code"
uv run ruff check . --fix
if errorlevel 1 goto error

call :log_heading "Formatting code"
uv run ruff format .
if errorlevel 1 goto error

echo.
call :log_heading "All done!"
pause
exit /b 0

:error
echo.
echo ERROR: Something went wrong. Process stopped.
pause
exit /b 1

:log_heading
call :log_heading "%~1"
exit /b 0