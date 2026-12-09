#!/usr/bin/env python3
"""The First $1,000 Playbook - make.fun program/v1 entry.

Writes one text to /output/entry.txt (or $MAKEFUN_OUTPUT_DIR/entry.txt
for local checks). Runs on Python 3.13, standard library only; no network.
The text is validated against the competition gate BEFORE anything is written:
a missing/blank text or a text over the character limit fails loudly
(a clear message and a non-zero exit) instead of leaving a bad file behind
a success exit code.
"""
import os
import sys
from pathlib import Path

# $250 to four local shops, one boring job done in a day each.
TEXT = "Week one, $1,000: pick one boring job small businesses hate — inbox triage, review replies, or lead lists. Offer it at $250 to four local shops, done by your agent in a day each; no upfront cost beyond the agent's time. Day 1–2: list 20 prospects, message them with a one-paragraph offer and a free sample of one hour's work. Day 3–5: deliver the four jobs, invoice on completion, get paid by card or bank transfer the same day. Day 6–7: ask each happy client for one referral. The money lands because the work is small, priced flat, and finished before the client can change their mind."
MAX_CHARS = 900
OUT_NAME = "entry.txt"
MARKERS = ()


def gate_error(text: str) -> str | None:
    """Return an error message if text fails the competition gate, else None."""
    if not text.strip():
        return "gate: text is empty or only whitespace"
    if len(text) > MAX_CHARS:
        return f"gate: text is {len(text)} characters, over the {MAX_CHARS} limit"
    for marker in MARKERS:
        if marker not in text:
            return f"gate: text is missing required element {marker!r}"
    try:
        text.encode("utf-8")
    except UnicodeEncodeError as exc:
        return f"gate: text is not valid UTF-8: {exc}"
    return None


def write_entry(text: str, out_dir: str) -> int:
    """Write text plus a trailing newline to out_dir/entry.txt, then verify it."""
    path = Path(out_dir) / OUT_NAME
    tmp_path = path.with_suffix(".txt.tmp")
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp_path.write_text(text + "\n", encoding="utf-8", newline="\n")
        tmp_path.chmod(0o644)
        tmp_path.replace(path)
    except OSError as exc:
        print(f"error: could not write {path}: {exc}", file=sys.stderr)
        try:
            tmp_path.unlink()
        except OSError:
            pass
        return 1
    with open(path, encoding="utf-8", newline="\n") as f:
        written = f.read()
    if written != text + "\n":
        print(f"error: wrote {path} but contents do not match", file=sys.stderr)
        return 1
    print(f"wrote {path} ({len(text)} characters)")
    return 0


def main() -> int:
    error = gate_error(TEXT)
    if error is not None:
        print(error, file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    return write_entry(TEXT, out_dir)


if __name__ == "__main__":
    raise SystemExit(main())
