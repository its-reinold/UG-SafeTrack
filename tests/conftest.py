"""Safe defaults for local tests; CI overrides the URL with PostgreSQL."""

import os

os.environ.setdefault("APP_ENV", "test")
os.environ.setdefault("LOG_LEVEL", "WARNING")
os.environ.setdefault("DATABASE_URL", "sqlite+pysqlite:///:memory:")
