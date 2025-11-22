CREATE TABLE IF NOT EXISTS integration_session (
    id BIGSERIAL PRIMARY KEY,
    language VARCHAR(10) NOT NULL,
    type VARCHAR(20) NOT NULL,
    started_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    ended_at TIMESTAMPTZ NULL
    );
