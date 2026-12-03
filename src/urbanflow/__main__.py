"""Minimal project entry point used by local checks and CI."""

from urbanflow import __version__


def main() -> None:
    """Print the current foundation status."""
    print(f"UrbanFlow Data Platform {__version__} - foundation")


if __name__ == "__main__":
    main()
