"""Repository bootstrap smoke tests."""
import disarray
from disarray.cli import main


def test_package_imports():
    assert disarray.__name__ == "disarray"


def test_cli_entrypoint_is_callable():
    assert callable(main)
