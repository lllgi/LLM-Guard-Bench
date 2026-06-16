"""Database engine, session management, and initialization."""

from __future__ import annotations

from collections.abc import Generator
from pathlib import Path

from sqlmodel import Session, SQLModel, create_engine

DEFAULT_DB_PATH = Path("data/llm_guard_bench.db")

_engines: dict[str, object] = {}


def get_engine(db_path: Path | str = DEFAULT_DB_PATH):
    """Get or create the SQLAlchemy engine (singleton per path)."""
    path = Path(db_path)
    key = str(path.resolve())
    if key not in _engines:
        path.parent.mkdir(parents=True, exist_ok=True)
        url = f"sqlite:///{path.as_posix()}"
        _engines[key] = create_engine(url, echo=False)
    return _engines[key]


def init_db(db_path: Path | str = DEFAULT_DB_PATH) -> None:
    """Create all tables if they don't exist."""
    # Import models so they register with SQLModel.metadata
    import llm_guard_bench.db.models  # noqa: F401

    engine = get_engine(db_path)
    SQLModel.metadata.create_all(engine)


def get_session(db_path: Path | str = DEFAULT_DB_PATH) -> Generator[Session, None, None]:
    """Yield a SQLModel session. For use as a FastAPI dependency."""
    engine = get_engine(db_path)
    with Session(engine) as session:
        yield session
