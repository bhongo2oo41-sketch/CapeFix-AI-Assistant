"""Reusable FastAPI dependencies.

``Annotated`` aliases keep endpoint signatures short and consistent:

    def endpoint(db: DbSession): ...

instead of repeating ``db: Session = Depends(get_db)`` everywhere.
"""

from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.core.db import get_db

DbSession = Annotated[Session, Depends(get_db)]
AppSettings = Annotated[Settings, Depends(get_settings)]
