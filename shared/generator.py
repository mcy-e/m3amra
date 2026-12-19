"""Seeded instance generator stubs."""

from shared.models import Instance


def generate_instance(n_customers: int, seed: int) -> Instance:
    """Generate a reproducible delivery instance."""
    # TODO :: implement instance generation
    pass


def generate_noisy_addresses(base_addresses: list[str], seed: int) -> list[str]:
    """Generate a list of noisy address strings."""
    # TODO :: implement noisy address generation
    pass
