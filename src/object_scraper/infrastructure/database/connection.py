"""SQLAlchemy 2.x + SQLite WAL engine, session factory, migrations, and startup recovery."""

from __future__ import annotations

import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any, cast

from sqlalchemy import CursorResult, Engine, create_engine, event, select, update
from sqlalchemy.orm import Session, sessionmaker

from object_scraper.common.time_utils import utc_now_iso
from object_scraper.infrastructure.database.orm_models import (
    Base,
    SchemaMigrationORM,
    ScrapingJobItemORM,
    ScrapingJobORM,
)

SCHEMA_VERSION = "002_sqlalchemy_mvp_v0_1"


class DatabaseManager:
    """Manages SQLAlchemy Engine/Sessionmaker over SQLite with WAL, FK, and busy_timeout."""

    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self._engine: Engine | None = None
        self._session_factory: sessionmaker[Session] | None = None

    @property
    def engine(self) -> Engine:
        if self._engine is None:
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
            eng = create_engine(
                f"sqlite:///{self.db_path.resolve().as_posix()}",
                future=True,
                connect_args={"check_same_thread": False, "timeout": 5.0},
            )

            @event.listens_for(eng, "connect")
            def _set_sqlite_pragmas(dbapi_conn: Any, _record: Any) -> None:
                if isinstance(dbapi_conn, sqlite3.Connection):
                    cursor = dbapi_conn.cursor()
                    cursor.execute("PRAGMA foreign_keys = ON;")
                    cursor.execute("PRAGMA busy_timeout = 5000;")
                    cursor.execute("PRAGMA journal_mode = WAL;")
                    cursor.close()

            self._engine = eng
            self._session_factory = sessionmaker(bind=eng, autoflush=False, expire_on_commit=False)
        return self._engine

    def initialize(self) -> None:
        """Create schema idempotently and record migration version."""
        eng = self.engine
        Base.metadata.create_all(eng)
        with self.session() as sess:
            existing = sess.scalar(
                select(SchemaMigrationORM).where(SchemaMigrationORM.version == SCHEMA_VERSION)
            )
            if existing is None:
                sess.add(SchemaMigrationORM(version=SCHEMA_VERSION, applied_at=utc_now_iso()))

    @contextmanager
    def session(self) -> Iterator[Session]:
        """Yield a transactional SQLAlchemy Session scoped to a single operation."""
        _ = self.engine
        if self._session_factory is None:
            raise RuntimeError("DatabaseManager session factory was not initialized.")
        sess = self._session_factory()
        try:
            yield sess
            sess.commit()
        except Exception:
            sess.rollback()
            raise
        finally:
            sess.close()

    def recover_interrupted_jobs(self) -> int:
        """Transition any jobs left RUNNING across an app restart cleanly to FAILED."""
        now = utc_now_iso()
        with self.session() as sess:
            res = sess.execute(
                update(ScrapingJobORM)
                .where(ScrapingJobORM.status == "RUNNING")
                .values(
                    status="FAILED",
                    is_paused=0,
                    completed_at=now,
                    error_summary="Interrupted by application restart. Use Retry to resume.",
                )
            )
            sess.execute(
                update(ScrapingJobItemORM)
                .where(ScrapingJobItemORM.status == "RUNNING")
                .values(
                    status="FAILED",
                    error_type="transient",
                    error_message="Interrupted by application restart.",
                    completed_at=now,
                )
            )
            return int(cast(CursorResult[Any], res).rowcount or 0)

    def dispose(self) -> None:
        """Release underlying SQLAlchemy connection pool."""
        if self._engine is not None:
            self._engine.dispose()
            self._engine = None
            self._session_factory = None
