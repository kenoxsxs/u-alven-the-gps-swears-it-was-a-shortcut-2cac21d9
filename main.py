"""The navigator's excuse, written down exactly as spoken.

A GPS sent its driver into a cornfield and refuses to see the problem.
The gate is simple, and the program respects it: one line, no more than
two hundred characters, plain UTF-8, nothing but the excuse itself.
This program takes the excuse, checks it against the gate, writes it to
the file the grader reads, and then reads that file back to prove every
byte landed where it belongs.
"""

from hashlib import sha256
from os import environ, open as os_open
import pathlib


GPS_EXCUSE = (
    "I said turn left. You turned left. "
    "We are in a cornfield. I do not see the problem."
)


def gps(line: str) -> str:
    """Keep only an excuse the gate accepts; anything else is refused."""
    if not line.strip():
        raise ValueError("an excuse cannot be blank or only whitespace")
    if line.strip() != line:
        raise ValueError("an excuse cannot start or end with whitespace")
    if "\n" in line or "\r" in line:
        raise ValueError("an excuse must fit on one line")
    if len(line) > 200:
        raise ValueError("an excuse must be at most 200 characters")
    return line


def road_dir() -> pathlib.Path:
    """The folder the grader watches, made ready before anything lands."""
    raw = environ.get("MAKEFUN_OUTPUT_DIR") or "output"
    folder = pathlib.Path(raw)
    folder.mkdir(mode=0o777, parents=True, exist_ok=True)
    return folder


def excuse(target: pathlib.Path, line: str) -> bytes:
    """Put the excuse on disk with no trailing newline, return its bytes."""
    payload = bytes(line, "utf-8")
    with open(target, "w", encoding="utf-8", errors="strict", newline="", closefd=True, opener=os_open) as handle:
        handle.write(line)
    return payload


def check_excuse(target: pathlib.Path, payload: bytes) -> None:
    """Read the file back and demand it matches the excuse exactly."""
    with open(target, "rb") as handle:
        found = handle.read()
    if found != payload:
        raise ValueError("the file on disk does not match the excuse")
    spoken = found.decode("utf-8", errors="strict")
    if spoken != GPS_EXCUSE:
        raise ValueError("the file on disk is not the excuse")
    if spoken.strip() != spoken or "\n" in spoken:
        raise ValueError("the file on disk is padded or split across lines")


def recalculate() -> None:
    """Check the excuse, write it, prove it, then report its fingerprint."""
    line = gps(GPS_EXCUSE)
    target = road_dir().joinpath("entry.txt")
    payload = excuse(target, line)
    check_excuse(target, payload)
    digest = sha256(payload).hexdigest()
    print(f"recalculated {target} -> {len(payload)} bytes, sha256 {digest}")


# The grader runs this file as a script, so the excuse is written now.
recalculate()
