"""Rebuild the interaction chain after an atom, tag or link change (rule HMD-health), stopping at the first failure:
extract tools/atoms.py -> interactions.py -> interaction_links.py -> tools/build_data.py --strict -> node tools/health.js.
Usage: python tools/rebuild.py [--from interactions|links|site|health]
"""
import os
import subprocess
import sys

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
X = os.path.join(HERE, "..", "_hmd_extract")
STEPS = [
    ("atoms", X, [sys.executable, "tools/atoms.py"]),
    ("interactions", X, [sys.executable, "tools/interactions.py"]),
    ("links", X, [sys.executable, "tools/interaction_links.py"]),
    ("site", HERE, [sys.executable, "tools/build_data.py", "--strict"]),
    ("health", HERE, ["node", "tools/health.js"]),
]


def main():
    start = sys.argv[sys.argv.index("--from") + 1] if "--from" in sys.argv else "atoms"
    names = [s[0] for s in STEPS]
    if start not in names:
        raise SystemExit("--from must be one of " + ", ".join(names))
    for name, cwd, cmd in STEPS[names.index(start):]:
        print("== " + name, flush=True)
        r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        print("\n".join((r.stdout + r.stderr).strip().splitlines()[-4:]), flush=True)
        if r.returncode:
            raise SystemExit("rebuild stopped at %s (exit %d)" % (name, r.returncode))


if __name__ == "__main__":
    main()
