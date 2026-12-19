"""JSON loading and saving stubs for problem instances."""

from pathlib import Path

from shared.models import Instance


def load_instance(path: Path) -> Instance:
    """Load a problem instance from a JSON file."""
    # TODO :: implement loading from locked JSON schema
    pass


def save_instance(instance: Instance, path: Path) -> None:
    """Save a problem instance to a JSON file."""
    # TODO :: implement saving to locked JSON schema
    pass


def load_addresses(path: Path) -> list[str]:
    """Load customer address lines from a file."""
    # TODO :: implement address file loading
    pass
