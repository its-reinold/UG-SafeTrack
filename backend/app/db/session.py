"""SQLAlchemy engine/session foundation.

Creating the engine does not open a database connection. Actual connectivity
will be exercised when a future repository/service uses a session.
"""

import os

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg://ug_safetrack:local_dev_only_not_for_production@localhost:5432/ug_safetrack",
)

engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
