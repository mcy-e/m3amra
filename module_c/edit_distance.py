"""Edit distance stubs for task C3."""

from typing import Any


def edit_distance(
    source: str,
    target: str,
) -> tuple[tuple[int, list[tuple[str, str]]], dict[str, Any]]:
    """Compute Levenshtein distance and alignment between two strings."""
    # TODO :: implement C3 edit distance with alignment
    pass


def find_duplicate_addresses(
    addresses: list[str],
    threshold: int,
) -> tuple[list[tuple[int, int, int]], dict[str, Any]]:
    """Flag candidate duplicate addresses within an edit-distance threshold."""
    # TODO :: implement C3 duplicate address detection
    pass
