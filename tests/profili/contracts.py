"""Discover the portable profile tests. The exact Windows banks run separately."""

from pathlib import Path


def load_tests(loader, _tests, _pattern):
    modules = [f"{__package__}.{path.stem}" for path in sorted(Path(__file__).parent.glob("test_*.py"))
               if path.stem != "test_it_parity"]
    if not modules:
        raise RuntimeError("No portable profile tests discovered")
    return loader.loadTestsFromNames(modules)
