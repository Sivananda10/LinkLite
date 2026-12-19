ALTER TABLE urls
    ADD COLUMN IF NOT EXISTS is_custom BOOLEAN NOT NULL DEFAULT FALSE;

UPDATE urls
SET is_custom = short_code !~ '^[A-Za-z0-9]{7}$'
WHERE is_custom = FALSE;

ALTER TABLE urls
    DROP CONSTRAINT IF EXISTS uq_urls_user_normalized;

ALTER TABLE urls
    ADD CONSTRAINT uq_urls_user_normalized_type
    UNIQUE (user_id, normalized_url, is_custom);
