"""Run the bundled WM CLI as a Python module."""
from .entrypoint import main


if __name__ == "__main__":
    raise SystemExit(main())
