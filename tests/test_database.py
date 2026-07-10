"""Database helper tests using a lightweight local engine."""

from sqlalchemy import text

from src.database import DatabaseManager


def test_database_healthcheck_with_sqlite() -> None:
    """Connectivity health check should work across SQLAlchemy engines."""
    database = DatabaseManager("sqlite+pysqlite:///:memory:")
    assert database.healthcheck()
    with database.engine.begin() as connection:
        connection.execute(text("CREATE TABLE example (id INTEGER PRIMARY KEY)"))
    assert "example" in database.list_tables()

