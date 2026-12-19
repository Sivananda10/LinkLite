CREATE TABLE users (
    id VARCHAR(36) PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL
);

CREATE INDEX ix_users_email ON users(email);

CREATE TABLE urls (
    id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(36) NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    original_url TEXT NOT NULL,
    normalized_url TEXT NOT NULL,
    short_code VARCHAR(32) UNIQUE NOT NULL,
    is_custom BOOLEAN NOT NULL DEFAULT FALSE,
    click_count BIGINT NOT NULL DEFAULT 0,
    created_at TIMESTAMPTZ NOT NULL,
    expires_at TIMESTAMPTZ,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    CONSTRAINT uq_urls_user_normalized_type UNIQUE (user_id, normalized_url, is_custom)
);

CREATE INDEX ix_urls_user_id ON urls(user_id);
CREATE UNIQUE INDEX ix_urls_short_code ON urls(short_code);

CREATE TABLE clicks (
    id VARCHAR(36) PRIMARY KEY,
    url_id VARCHAR(36) NOT NULL REFERENCES urls(id) ON DELETE CASCADE,
    clicked_at TIMESTAMPTZ NOT NULL,
    referrer TEXT,
    device_type VARCHAR(32)
);

CREATE INDEX ix_clicks_url_clicked ON clicks(url_id, clicked_at);
