"""Lab 4: kill the process right after a credit is written, then resume the thread.

Runs the real CLI in subprocesses so the crash is a genuine os._exit, not an exception.
Usage: uv run python scripts/crash_demo.py [sync|exit] [--no-idempotency]
"""
import os
import sqlite3
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
durability = sys.argv[1] if len(sys.argv) > 1 else "sync"
env = {**os.environ, "PARCELOPS_CKPT": str(ROOT / "data" / "crash_ckpt.db"),
       "PARCELOPS_DURABILITY": durability}
if "--no-idempotency" in sys.argv:
    env["PARCELOPS_NO_IDEMPOTENCY"] = "1"
Path(env["PARCELOPS_CKPT"]).unlink(missing_ok=True)


def cli(*args, **extra):
    r = subprocess.run(["parcelops", *args, "--thread", "crash1", "--model", "fake"],
                       env={**env, **extra}, capture_output=True, text=True)
    lines = [l for l in r.stdout.splitlines() if not l.startswith("  ·")]
    print(f"$ parcelops {args[0]} {' '.join(args[1:])}  -> exit {r.returncode}")
    for l in lines or [r.stderr.strip()[-300:]]:
        print("   " + (l if len(l) < 170 else l[:167] + "..."))
    return r.returncode


def credits():
    with sqlite3.connect(ROOT / "data" / "larkspur.db") as c:
        return c.execute("SELECT amount_gbp, idempotency_key FROM credits "
                         "WHERE shipment_id='LK-1001'").fetchall()


subprocess.run(["parcelops", "seed"], env=env, capture_output=True)
print(f"durability={durability}  idempotency={'off' if 'PARCELOPS_NO_IDEMPOTENCY' in env else 'on'}")
cli("run", "My parcel LK-1001 arrived smashed")
cli("resume", "--approve", PARCELOPS_CRASH_AFTER_WRITE="1")
print("credits after crash:", credits())
cli("state")
cli("resume")  # no decision: just continue the thread from its last checkpoint
print("credits after resume:", credits())
