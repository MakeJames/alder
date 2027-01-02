"""Dependencies provided by the running web application."""

from typing import cast

from fastapi import Request

from alder.persistence import Persistence


def get_db(request: Request) -> Persistence:
    """Retrieve the persistence instance initialised at startup.

    Args:
        request: The active web request.

    Returns:
        The process-local persistence instance.

    """
    return cast(Persistence, request.app.state.db)
