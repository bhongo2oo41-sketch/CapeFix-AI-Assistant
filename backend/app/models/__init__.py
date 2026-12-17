"""SQLAlchemy ORM models.

Every model module must be imported here so that ``Base.metadata`` knows about
all tables. Alembic relies on this to autogenerate migrations.
"""

from app.models.base import Base

__all__ = ["Base"]
