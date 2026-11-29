#!/usr/bin/env bash
# PostToolUse hook: format and lint-fix the Python file Claude just edited.
file=$(python3 -c 'import json,sys; print(json.load(sys.stdin).get("tool_input",{}).get("file_path",""))')
[[ "$file" == *.py ]] || exit 0
cd "$CLAUDE_PROJECT_DIR" || exit 0
uv run ruff format "$file" >/dev/null 2>&1
uv run ruff check --fix "$file" >/dev/null 2>&1
exit 0   # never block on formatting
