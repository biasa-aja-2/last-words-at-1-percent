"""a phone's last words at 1% battery (make.fun: Last Words at 1 Percent).

Writes the single entry line to /output/entry.txt (or
$MAKEFUN_OUTPUT_DIR/entry.txt when set), exactly as the judge reads it.

Judge gate (see bounty rules / kit):
  * exactly ONE line -- no embedded newline, no trailing newline;
  * 1-200 characters, UTF-8, not whitespace-only;
  * the line is the phone's own last words at 1% battery

The line is assembled from three beats (setup / deed / farewell) so
the wording stays editable in one place, and every run re-validates
the gate before writing anything, so a future edit that breaks the
format fails loudly instead of submitting bad output.

Pure standard library only; deterministic -- the same line every run.
"""

import os
import sys

# The entry line, as three beats.  Joined in build_line() to:
#   "1% left. Using my final charge to autocorrect your last text to
#    'per my last email.' Tell my charger I loved it."
# The farewell is rewritten: instead of the flat "Goodbye, and you are
# welcome", the phone's last words are a love note to its charger --
# a last-words beat that only a dying phone could say.
_SETUP = "1% left. Using my final charge to autocorrect your last text"
_DEED = "to 'per my last email.'"
_FAREWELL = "Tell my charger I loved it"

MIN_LENGTH = 1
MAX_LENGTH = 200
OUTPUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
OUTPUT_PATH = os.path.join(OUTPUT_DIR, "entry.txt")


def build_line() -> str:
    """Assemble the single entry line from its three beats."""
    return "{setup} {deed} {farewell}.".format(
        setup=_SETUP, deed=_DEED, farewell=_FAREWELL
    )


def validate(line: str) -> None:
    """Enforce the judge's gate; raise ValueError on any violation."""
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be a single line (no newline)")
    if any(ord(ch) < 32 for ch in line):
        raise ValueError("entry must not contain control characters")
    if not MIN_LENGTH <= len(line) <= MAX_LENGTH:
        raise ValueError(
            f"entry must be {MIN_LENGTH}-{MAX_LENGTH} characters, "
            f"got {len(line)}"
        )
    if line != line.strip():
        raise ValueError("entry must not have leading/trailing spaces")
    if not line.strip():
        raise ValueError("entry must not be whitespace-only")
    if "  " in line:
        raise ValueError("entry must not contain double spaces")
    if " ." in line:
        raise ValueError("entry must not have a space before the full stop")
    if not line.endswith("."):
        raise ValueError("entry must end with a full stop")


def main() -> int:
    line = build_line()
    try:
        validate(line)
    except ValueError as exc:
        print(f"invalid entry: {exc}", file=sys.stderr)
        return 1
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8", newline="") as f:
        f.write(line)
    os.chmod(OUTPUT_PATH, 0o644)
    print(line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
