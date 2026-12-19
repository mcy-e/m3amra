"""Sorting stubs for task A3."""

from typing import Any, Callable


def insertion_sort(
    items: list[Any],
    key: Callable[[Any], Any] | None = None,
) -> tuple[list[Any], dict[str, Any]]:
    """Sort items with insertion sort."""
    # TODO :: implement insertion sort for small threshold
    pass


def merge_sort(
    items: list[Any],
    threshold: int = 0,
    key: Callable[[Any], Any] | None = None,
) -> tuple[list[Any], dict[str, Any]]:
    """Sort items with merge sort and insertion cutoff."""
    # TODO :: implement A3 merge sort
    pass


def quick_sort(
    items: list[Any],
    threshold: int = 0,
    key: Callable[[Any], Any] | None = None,
) -> tuple[list[Any], dict[str, Any]]:
    """Sort items with quicksort and insertion cutoff."""
    # TODO :: implement A3 quicksort
    pass
