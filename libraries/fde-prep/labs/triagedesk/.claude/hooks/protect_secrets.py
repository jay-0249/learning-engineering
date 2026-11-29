#!/usr/bin/env python3
"""PreToolUse hook: block any tool call that touches secret files.

Input: JSON on stdin with tool_name and tool_input.
Exit 2 + stderr message = block the call and tell Claude why. Exit 0 = no opinion.
"""
import json
import re
import sys

# A secret path: .env or .env.<anything except example>, secrets/, private keys.
# Matches at the start, after "/", or after a space/quote (so "cat .env" in Bash is caught).
SECRET = re.compile(
    r"""(^|[\s/'"=])(\.env(?!\.example\b)(\.[\w-]+)?\b|secrets/|id_rsa\b|[\w-]+\.pem\b)"""
)

data = json.load(sys.stdin)
tool = data.get("tool_name", "")
args = data.get("tool_input", {})
target = args.get("file_path") or args.get("command") or ""

if SECRET.search(target):
    print(f"Blocked by protect_secrets: {tool} on '{target}' touches a secret file. "
          "Use .env.example or ask the user.", file=sys.stderr)
    sys.exit(2)
sys.exit(0)
