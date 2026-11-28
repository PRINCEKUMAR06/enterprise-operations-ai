from app.database import normalize_database_url

def test_normalize_postgres_scheme():
    assert normalize_database_url("postgres://user:pass@host:5432/db") == "postgresql+psycopg://user:pass@host:5432/db"

def test_normalize_postgresql_scheme():
    assert normalize_database_url("postgresql://user:pass@host:5432/db") == "postgresql+psycopg://user:pass@host:5432/db"

def test_preserve_sqlite_scheme():
    assert normalize_database_url("sqlite:///./ops.db") == "sqlite:///./ops.db"
