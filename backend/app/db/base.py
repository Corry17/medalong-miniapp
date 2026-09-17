"""ORM 基类。Alembic 的 target_metadata 指向这里。"""

from __future__ import annotations

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass
