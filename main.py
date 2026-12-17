"""Entry point. With no arguments, runs the demo."""
import sys

from cli import run

if __name__ == "__main__":
    try:
        sys.exit(run())
    except KeyboardInterrupt:
        sys.exit(130)
