"""
    - Colored terminal logger.
    - They say Rust Devs love colors :) .

"""

import logging
import os

COLORS = {"DEBUG": "\033[36m", "INFO": "\033[32m", "WARNING": "\033[33m", "ERROR": "\033[31m"}
RESET = "\033[0m"


class ColorFormatter(logging.Formatter):
    """Prefix each message with a colored level tag."""

    def format(self, record):
        """Return the colored line for one record."""
        color = COLORS.get(record.levelname, "")
        return f"{color}[{record.levelname}]{RESET} {record.getMessage()}"


def get_logger(name):
    """Return a logger that prints colored tags."""
    os.system("")
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(ColorFormatter())
        logger.addHandler(handler)
        logger.setLevel(logging.DEBUG)
    return logger