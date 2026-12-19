from collections.abc import Generator
import re

from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import settings


class Base(DeclarativeBase):
    pass


connect_args = {"check_same_thread": False} if settings.database_url.startswith("sqlite") else {}
engine = create_engine(settings.database_url, pool_pre_ping=True, connect_args=connect_args)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def _is_legacy_custom_code(short_code: str) -> bool:
    return re.fullmatch(r"[A-Za-z0-9]{7}", short_code) is None


def migrate_url_link_types(bind=engine) -> None:
    inspector = inspect(bind)
    if not inspector.has_table("urls"):
        return

    columns = {column["name"] for column in inspector.get_columns("urls")}
    unique_constraints = inspector.get_unique_constraints("urls")
    expected_constraint = ("user_id", "normalized_url", "is_custom")
    if "is_custom" in columns and any(
        tuple(constraint["column_names"]) == expected_constraint
        for constraint in unique_constraints
    ):
        return

    if bind.dialect.name == "sqlite":
        _migrate_sqlite_url_link_types(bind, columns)
        return
    if bind.dialect.name == "postgresql":
        _migrate_postgres_url_link_types(bind, columns, unique_constraints)
        return
    raise RuntimeError(f"URL link-type migration is unsupported for {bind.dialect.name}")


def _migrate_sqlite_url_link_types(bind, columns: set[str]) -> None:
    expected_columns = {
        "id",
        "user_id",
        "original_url",
        "normalized_url",
        "short_code",
        "click_count",
        "created_at",
        "expires_at",
        "is_active",
    }
    if not expected_columns.issubset(columns) or columns - expected_columns - {"is_custom"}:
        raise RuntimeError("Cannot safely migrate the existing SQLite urls table schema")

    raw_connection = bind.raw_connection()
    cursor = raw_connection.cursor()
    try:
        cursor.execute("PRAGMA foreign_keys=OFF")
        cursor.execute("BEGIN")
        cursor.execute(
            """
            CREATE TABLE urls_link_type_upgrade (
                id VARCHAR(36) NOT NULL PRIMARY KEY,
                user_id VARCHAR(36) NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                original_url TEXT NOT NULL,
                normalized_url TEXT NOT NULL,
                short_code VARCHAR(32) NOT NULL,
                is_custom BOOLEAN NOT NULL DEFAULT 0,
                click_count BIGINT NOT NULL DEFAULT 0,
                created_at DATETIME NOT NULL,
                expires_at DATETIME,
                is_active BOOLEAN NOT NULL DEFAULT 1,
                CONSTRAINT uq_urls_user_normalized_type
                    UNIQUE (user_id, normalized_url, is_custom)
            )
            """
        )
        select_columns = (
            "id, user_id, original_url, normalized_url, short_code, click_count, "
            "created_at, expires_at, is_active"
        )
        if "is_custom" in columns:
            select_columns += ", is_custom"
        rows = cursor.execute(f"SELECT {select_columns} FROM urls").fetchall()
        migrated_rows = []
        for row in rows:
            is_custom = bool(row[9]) if "is_custom" in columns else _is_legacy_custom_code(row[4])
            migrated_rows.append((*row[:9], int(is_custom)))
        cursor.executemany(
            """
            INSERT INTO urls_link_type_upgrade (
                id, user_id, original_url, normalized_url, short_code, click_count,
                created_at, expires_at, is_active, is_custom
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            migrated_rows,
        )
        cursor.execute("DROP TABLE urls")
        cursor.execute("ALTER TABLE urls_link_type_upgrade RENAME TO urls")
        cursor.execute("CREATE INDEX ix_urls_user_id ON urls (user_id)")
        cursor.execute("CREATE UNIQUE INDEX ix_urls_short_code ON urls (short_code)")
        raw_connection.commit()
    except Exception:
        raw_connection.rollback()
        raise
    finally:
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()
        raw_connection.close()


def _migrate_postgres_url_link_types(bind, columns: set[str], unique_constraints) -> None:
    with bind.begin() as connection:
        if "is_custom" not in columns:
            connection.execute(
                text("ALTER TABLE urls ADD COLUMN is_custom BOOLEAN NOT NULL DEFAULT FALSE")
            )
            legacy_links = connection.execute(
                text("SELECT id, short_code FROM urls")
            ).all()
            for url_id, short_code in legacy_links:
                connection.execute(
                    text("UPDATE urls SET is_custom = :is_custom WHERE id = :url_id"),
                    {
                        "is_custom": _is_legacy_custom_code(short_code),
                        "url_id": url_id,
                    },
                )

        old_constraints = [
            constraint
            for constraint in unique_constraints
            if tuple(constraint["column_names"]) == ("user_id", "normalized_url")
        ]
        for constraint in old_constraints:
            name = connection.dialect.identifier_preparer.quote(constraint["name"])
            connection.execute(text(f"ALTER TABLE urls DROP CONSTRAINT {name}"))

        current_constraints = inspect(connection).get_unique_constraints("urls")
        if not any(
            tuple(constraint["column_names"])
            == ("user_id", "normalized_url", "is_custom")
            for constraint in current_constraints
        ):
            connection.execute(
                text(
                    "ALTER TABLE urls ADD CONSTRAINT uq_urls_user_normalized_type "
                    "UNIQUE (user_id, normalized_url, is_custom)"
                )
            )
