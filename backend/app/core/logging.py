"""Logging setup shared by the whole application."""

import logging


def configure_logging(level: str) -> None:
    """Configure the root logger with a consistent, readable format.

    Modules get their own logger with ``logging.getLogger(__name__)``; they
    inherit this format and level.
    """
    logging.basicConfig(
        level=level,
        format="%(asctime)s %(levelname)-8s %(name)s: %(message)s",
        force=True,  # Replace handlers set up earlier (e.g. by uvicorn reload)
    )
