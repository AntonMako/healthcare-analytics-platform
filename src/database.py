"""SQLAlchemy connectivity and read-only exploration helpers."""

from __future__ import annotations

import logging

import pandas as pd
from sqlalchemy import Engine, create_engine, inspect, text

from src.config import get_settings

LOGGER = logging.getLogger(__name__)


class DatabaseManager:
    """Manage PostgreSQL connectivity without opening connections at import."""

    def __init__(self, url: str | None = None) -> None:
        self.url = url or get_settings().database_url
        self._engine: Engine | None = None

    @property
    def engine(self) -> Engine:
        """Lazily construct and return the SQLAlchemy engine."""
        if self._engine is None:
            self._engine = create_engine(self.url, pool_pre_ping=True)
        return self._engine

    def healthcheck(self) -> bool:
        """Return whether a simple database query succeeds."""
        try:
            with self.engine.connect() as connection:
                return connection.execute(text("SELECT 1")).scalar_one() == 1
        except Exception:
            LOGGER.exception("Database health check failed")
            return False

    def list_tables(self) -> list[str]:
        """List database tables through SQLAlchemy inspection."""
        return inspect(self.engine).get_table_names()

    def preview(self, table: str, limit: int = 100) -> pd.DataFrame:
        """Safely preview a discovered table with a bounded row count."""
        if table not in self.list_tables():
            raise ValueError("Unknown table")
        safe_limit = min(max(limit, 1), 1000)
        return pd.read_sql(text(f'SELECT * FROM "{table}" LIMIT :limit'),
                           self.engine, params={"limit": safe_limit})

