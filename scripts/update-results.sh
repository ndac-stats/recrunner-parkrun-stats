
#!/bin/bash

set -e

log_heading() {
    echo "=== $1 ==="
}
log_heading "Syncing dependencies"
uv sync

log_heading Updating parkrun results
uv run -m src.ndac_parkrun_results.main

log_heading "Updating statistics associated with results"
uv run -m src.ndac_parkrun_results.statistics.attendance_streak --json
uv run -m src.ndac_parkrun_results.statistics.average_finisher --json
uv run -m src.ndac_parkrun_results.statistics.average_location --json
uv run -m src.ndac_parkrun_results.statistics.milestones --json
uv run -m src.ndac_parkrun_results.statistics.p_index --json
uv run -m src.ndac_parkrun_results.statistics.wilson_index_event --json

log_heading Staging results
git add website/src/data/results.json

log_heading Committing results
git commit -m "chore: parkrunner results updated"

log_heading Staging statistics
git add website/src/data/statistics

log_heading Committing statistics
git commit -m "chore: statistics updated"

log_heading Pushing to remote
git push

log_heading All done!
