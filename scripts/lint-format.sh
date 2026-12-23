#!/bin/bash

set -e

log_heading() {
    echo "=== $1 ==="
}

log_heading "Linting code"
uv run ruff check . --fix

log_heading "Formatting code"
uv run ruff format .

log_heading "All done!"