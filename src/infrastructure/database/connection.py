"""Database connection and session management"""

import os
import ssl
import tempfile
from pathlib import Path
from typing import Generator
from contextlib import contextmanager
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

from sqlalchemy import create_engine, event
from sqlalchemy.engine import Engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import NullPool, StaticPool

from src.common.constants import DEFAULT_DB_NAME, DATA_DIR, DB_TIMEOUT
from src.common.logger import logger


class DatabaseManager:
    """Manages database connections and sessions"""

    def __init__(self, db_path: str | None = None, in_memory: bool = False):
        """
        Initialize database manager.

        Args:
            db_path: Path to SQLite database file (default: data/student_grades.db)
            in_memory: If True, use in-memory database (for testing)
        """
        if in_memory:
            self.db_url = "sqlite:///:memory:"
            self.engine = create_engine(
                self.db_url,
                connect_args={"check_same_thread": False},
                poolclass=StaticPool,
                echo=False,
            )
        else:
            env_db_url = os.environ.get("DATABASE_URL") or os.environ.get("POSTGRES_URL")
            if env_db_url and db_path is None:
                if env_db_url.startswith("postgres://"):
                    env_db_url = env_db_url.replace("postgres://", "postgresql+pg8000://", 1)
                elif env_db_url.startswith("postgresql://"):
                    env_db_url = env_db_url.replace("postgresql://", "postgresql+pg8000://", 1)

                parsed = urlparse(env_db_url)
                query_params = dict(parse_qsl(parsed.query))
                sslmode = query_params.pop("sslmode", None)
                query_params.pop("channel_binding", None)
                clean_url = urlunparse(parsed._replace(query=urlencode(query_params)))

                connect_args = {}
                if sslmode and sslmode != "disable":
                    connect_args["ssl_context"] = ssl.create_default_context()

                self.db_url = clean_url
                self.engine = create_engine(
                    self.db_url,
                    connect_args=connect_args,
                    pool_pre_ping=True,
                    echo=False,
                )
            else:
                if db_path is None:
                    if os.environ.get("VERCEL"):
                        data_dir = Path(tempfile.gettempdir())
                    else:
                        data_dir = Path(DATA_DIR)
                        data_dir.mkdir(exist_ok=True)
                    db_path = str(data_dir / DEFAULT_DB_NAME)

                self.db_path = Path(db_path)
                self.db_url = f"sqlite:///{self.db_path}"

                self.engine = create_engine(
                    self.db_url,
                    connect_args={"check_same_thread": False, "timeout": DB_TIMEOUT},
                    poolclass=NullPool,
                    echo=False,
                )

        # Enable foreign keys for SQLite
        if self.db_url.startswith("sqlite"):
            @event.listens_for(Engine, "connect")
            def set_sqlite_pragma(dbapi_conn, connection_record):
                cursor = dbapi_conn.cursor()
                cursor.execute("PRAGMA foreign_keys=ON")
                cursor.close()

        self.SessionLocal = sessionmaker(
            autocommit=False,
            autoflush=False,
            expire_on_commit=False,
            bind=self.engine,
        )

        logger.info(f"Database initialized: {self.db_url}")

    def create_all_tables(self):
        """Create all database tables"""
        from src.infrastructure.database.models import Base

        Base.metadata.create_all(bind=self.engine)
        logger.info("Database tables created")

    def drop_all_tables(self):
        """Drop all database tables (use with caution!)"""
        from src.infrastructure.database.models import Base

        Base.metadata.drop_all(bind=self.engine)
        logger.warning("All database tables dropped")

    def get_session(self) -> Session:
        """
        Get a new database session.

        Returns:
            SQLAlchemy Session instance
        """
        return self.SessionLocal()

    @contextmanager
    def session_scope(self) -> Generator[Session, None, None]:
        """
        Provide a transactional scope for database operations.

        Yields:
            SQLAlchemy Session instance

        Example:
            with db_manager.session_scope() as session:
                student = session.query(StudentModel).first()
        """
        session = self.SessionLocal()
        try:
            yield session
            session.commit()
        except Exception as e:
            session.rollback()
            logger.error(f"Database transaction failed: {e}")
            raise
        finally:
            session.close()


# Global database manager instance (initialized in main.py)
_db_manager: DatabaseManager | None = None


def initialize_database(db_path: str | None = None, in_memory: bool = False) -> DatabaseManager:
    """
    Initialize the global database manager.

    Args:
        db_path: Path to database file
        in_memory: Use in-memory database

    Returns:
        DatabaseManager instance
    """
    global _db_manager
    _db_manager = DatabaseManager(db_path=db_path, in_memory=in_memory)
    _db_manager.create_all_tables()
    return _db_manager


def get_db_manager() -> DatabaseManager:
    """
    Get the global database manager instance.

    Returns:
        DatabaseManager instance

    Raises:
        RuntimeError: If database not initialized
    """
    if _db_manager is None:
        raise RuntimeError("Database not initialized. Call initialize_database() first.")
    return _db_manager
