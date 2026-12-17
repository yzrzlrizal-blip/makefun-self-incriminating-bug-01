"""Validate and emit one self-incriminating bug-report subject line.

The gate for this bounty accepts UTF-8 text of 1 to 200 characters that is
not only white space. The brief asks for a single subject line, so this
entry also holds itself to one line, a BUG: prefix, and the concrete
details that make the reporter the obvious culprit.
"""

import os
from pathlib import Path

MAX_CHARS = 200
REQUIRED_TOKENS = ("BUG:", "screenshots", "lock screen", "volume up")


def checked_line(raw: bytes) -> bytes:
    text = raw.decode("utf-8")  # raises on anything that is not UTF-8
    line = text.strip()
    if not line:
        raise ValueError("entry is only white space")
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be a single subject line")
    if len(line) > MAX_CHARS:
        raise ValueError(f"entry is {len(line)} characters, over {MAX_CHARS}")
    missing = [token for token in REQUIRED_TOKENS if token not in line]
    if missing:
        raise ValueError(f"entry is missing required detail: {missing}")
    if not line.startswith("BUG:"):
        raise ValueError("entry must open like a bug-report subject")
    return (line + "\n").encode("utf-8")


def main() -> None:
    here = Path(__file__).resolve().parent
    payload = checked_line((here / "entry.txt").read_bytes())
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    output_dir.mkdir(parents=True, exist_ok=True)
    staging = output_dir / "entry-staging.txt"
    staging.write_bytes(payload)
    os.chmod(staging, 0o644)
    os.replace(staging, output_dir / "entry.txt")


if __name__ == "__main__":
    main()
