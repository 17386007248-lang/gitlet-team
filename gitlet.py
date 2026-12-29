"""Run from the directory containing the files being versioned."""
import sys
from pathlib import Path

from core.commands import run
from core.repo import Error


def main(argv):
    try:
        run(Path.cwd(), argv)
    except Error as exc:
        print(exc)
        return 1
    except (OSError, ValueError, KeyError, TypeError, OverflowError) as exc:
        print(f"Repository or file error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
