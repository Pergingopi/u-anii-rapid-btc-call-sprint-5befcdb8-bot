"""Rapid BTC Call Sprint — one tight line on where Bitcoin goes next.

Fixed call, set from a fresh price check on 5 Dec 2026 ~08:03 WIB
(CoinGecko public API, no key): BTC $44,026, 24h high $52,551 / low
$42,615, -16.8% in 24h, -26.4% in 7 days, after the drop below $46,000.

The read: a bounce, not a continuation. A 17% capitulation day leaves
the $42,615 flush low as the line that decides the next move — hold it
and Bitcoin reclaims $47,000-$48,000 by Sunday; lose it on a daily
close and the bounce thesis is dead. One sentence, one direction, one
level, one timeframe, one invalidation, so the market can prove it
wrong. The program writes exactly this text to /output/entry.txt.
"""

import shutil
import sys
import tempfile
from pathlib import Path

ENTRY_CALL = (
    "BTC reclaims $47,000-$48,000 by Sunday: the $42,615 capitulation "
    "low holds after a 17% flush, and the call is wrong on a daily "
    "close below $42,000."
)

GATE_MIN_CHARS = 1
GATE_MAX_CHARS = 160
DEFAULT_OUTPUT_DIR = Path("/output")
ENTRY_FILENAME = "entry.txt"


def check_call(text):
    """Fail fast unless the call passes the gate: 1-160 chars, non-blank."""
    if not text.strip():
        raise ValueError("entry is blank")
    if not GATE_MIN_CHARS <= len(text) <= GATE_MAX_CHARS:
        raise ValueError(
            f"entry is {len(text)} characters, gate needs "
            f"{GATE_MIN_CHARS}-{GATE_MAX_CHARS}"
        )


def empty_output_dir(directory):
    """Clear a directory's contents without removing the directory.

    The grader mounts the output folder, so deleting the folder itself
    would remove the mount point and fail the run.
    """
    for item in directory.iterdir():
        if item.is_dir() and not item.is_symlink():
            shutil.rmtree(item)
        else:
            item.unlink()


def write_entry(directory, text):
    """Publish the call to entry.txt, atomically, world-readable.

    The staging file is created inside the output directory so the
    rename stays on one filesystem, and the result is chmod 0644:
    the grader runs as a different user and cannot read a 0600 file.
    """
    directory.mkdir(parents=True, exist_ok=True)
    empty_output_dir(directory)
    target = directory / ENTRY_FILENAME
    staging = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="\n",
            dir=directory,
            prefix=".entry-",
            suffix=".tmp",
            delete=False,
        ) as handle:
            staging = Path(handle.name)
            handle.write(text)
        staging.chmod(0o644)
        staging.replace(target)
    except BaseException:
        if staging is not None:
            staging.unlink(missing_ok=True)
        raise
    target.chmod(0o644)
    return target


def main(argv):
    output_dir = Path(argv[1]) if len(argv) > 1 else DEFAULT_OUTPUT_DIR
    check_call(ENTRY_CALL)
    target = write_entry(output_dir, ENTRY_CALL)
    print(f"wrote {target} ({len(ENTRY_CALL)} characters)")
    print(ENTRY_CALL)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
