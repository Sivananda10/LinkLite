from sqlalchemy import create_engine, inspect, text
from sqlalchemy.pool import StaticPool

from app.database import migrate_url_link_types


def test_sqlite_link_type_migration_preserves_links_and_clicks():
    engine = create_engine("sqlite://", poolclass=StaticPool)
    with engine.begin() as connection:
        connection.execute(
            text(
                """
                CREATE TABLE users (
                    id VARCHAR(36) PRIMARY KEY,
                    email VARCHAR(255) NOT NULL,
                    password_hash TEXT NOT NULL,
                    created_at DATETIME NOT NULL
                )
                """
            )
        )
        connection.execute(
            text(
                """
                CREATE TABLE urls (
                    id VARCHAR(36) PRIMARY KEY,
                    user_id VARCHAR(36) NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                    original_url TEXT NOT NULL,
                    normalized_url TEXT NOT NULL,
                    short_code VARCHAR(32) NOT NULL,
                    click_count BIGINT NOT NULL DEFAULT 0,
                    created_at DATETIME NOT NULL,
                    expires_at DATETIME,
                    is_active BOOLEAN NOT NULL DEFAULT 1,
                    CONSTRAINT uq_urls_user_normalized UNIQUE (user_id, normalized_url)
                )
                """
            )
        )
        connection.execute(
            text(
                """
                CREATE TABLE clicks (
                    id VARCHAR(36) PRIMARY KEY,
                    url_id VARCHAR(36) NOT NULL REFERENCES urls(id) ON DELETE CASCADE,
                    clicked_at DATETIME NOT NULL,
                    referrer TEXT,
                    device_type VARCHAR(32)
                )
                """
            )
        )
        connection.execute(
            text(
                """
                INSERT INTO users (id, email, password_hash, created_at)
                VALUES ('user-1', 'migration@example.com', 'hash', '2026-01-01T00:00:00')
                """
            )
        )
        connection.execute(
            text(
                """
                INSERT INTO urls (
                    id, user_id, original_url, normalized_url, short_code,
                    click_count, created_at, is_active
                ) VALUES
                    ('url-generated', 'user-1', 'https://example.com/a',
                     'https://example.com/a', 'aB123cd', 1, '2026-01-01T00:00:00', 1),
                    ('url-custom', 'user-1', 'https://example.com/b',
                     'https://example.com/b', 'my-link', 2, '2026-01-02T00:00:00', 1)
                """
            )
        )
        connection.execute(
            text(
                """
                INSERT INTO clicks (id, url_id, clicked_at, referrer, device_type)
                VALUES ('click-1', 'url-generated', '2026-01-03T00:00:00', NULL, 'desktop')
                """
            )
        )

    migrate_url_link_types(engine)
    migrate_url_link_types(engine)

    with engine.connect() as connection:
        link_types = dict(
            connection.execute(text("SELECT short_code, is_custom FROM urls")).all()
        )
        assert link_types == {"aB123cd": 0, "my-link": 1}
        assert connection.scalar(text("SELECT COUNT(*) FROM clicks")) == 1
        assert connection.execute(text("PRAGMA foreign_key_check")).all() == []

    constraints = inspect(engine).get_unique_constraints("urls")
    assert any(
        constraint["column_names"] == ["user_id", "normalized_url", "is_custom"]
        for constraint in constraints
    )
    engine.dispose()
