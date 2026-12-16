CREATE TABLE IF NOT EXISTS github_tokens (
    github_user_id BIGINT PRIMARY KEY,
    login TEXT NOT NULL,
    token_ciphertext BYTEA NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
