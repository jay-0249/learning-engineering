#!/usr/bin/env python3
"""Stop hook: don't let Claude finish while tests fail, if Claude changed code this session.

Exit 2 + stderr = Claude keeps working with the message as feedback.
Lessons learned: nudge once (stop_hook_active), and gate only sessions that edited files; a read-only review session can't fix
tests, so blocking it just burns turns until the continuation cap.
"""
import json
import os
import subprocess
import sys

data = json.load(sys.stdin)
if data.get("stop_hook_active"):
    sys.exit(0)  # we already nudged once this turn; don't loop (docs: check stop_hook_active)
EDIT_TOOLS = ('"name":"Edit"', '"name":"Write"', '"name":"MultiEdit"', '"name":"NotebookEdit"')
try:
    transcript = open(data.get("transcript_path", ""), encoding="utf-8").read().replace(" ", "")
except OSError:
    transcript = ""
if not any(t in transcript for t in EDIT_TOOLS):
    sys.exit(0)  # Claude didn't edit anything this session

os.chdir(os.environ.get("CLAUDE_PROJECT_DIR", "."))
r = subprocess.run(["uv", "run", "pytest", "-q", "-x"], capture_output=True, text=True)
if r.returncode != 0:
    tail = "\n".join(r.stdout.strip().splitlines()[-15:])
    print(f"Tests are failing; fix them before finishing:\n{tail}", file=sys.stderr)
    sys.exit(2)
sys.exit(0)
