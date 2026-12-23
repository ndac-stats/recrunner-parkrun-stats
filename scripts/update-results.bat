
@echo off
setlocal

call :log_heading "Syncing dependencies"
uv sync
if errorlevel 1 goto error

call :log_heading "Updating parkrun results"
uv run -m src.ndac_parkrun_results.main
if errorlevel 1 goto error

call :log_heading "Updating statistics associated with results"
uv run -m src.ndac_parkrun_results.statistics.attendance_streak --json
uv run -m src.ndac_parkrun_results.statistics.average_finisher --json
uv run -m src.ndac_parkrun_results.statistics.average_location --json
uv run -m src.ndac_parkrun_results.statistics.milestones --json
uv run -m src.ndac_parkrun_results.statistics.p_index --json
uv run -m src.ndac_parkrun_results.statistics.wilson_index_event --json

call :log_heading "Staging results"
git add website/src/data/results.json
if errorlevel 1 goto error

call :log_heading "Committing results"
git commit -m "chore: parkrunner results updated"
if errorlevel 1 goto error

call :log_heading "Staging statistics"
git add website/src/data/statistics
if errorlevel 1 goto error

call :log_heading "Committing statistics"
git commit -m "chore: statistics updated"
if errorlevel 1 goto error

call :log_heading "Pushing to remote"
git push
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
echo " === %~1 === "
exit /b 0