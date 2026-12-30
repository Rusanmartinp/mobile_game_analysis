CREATE TABLE IF NOT EXISTS players (
    userid BIGINT PRIMARY KEY,
    version VARCHAR(20) NOT NULL CHECK (version IN ('gate_30', 'gate_40')),
    sum_gamerounds INTEGER NOT NULL CHECK (sum_gamerounds >= 0),
    retention_1 BOOLEAN NOT NULL,
    retention_7 BOOLEAN NOT NULL,
    loaded_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_players_version ON players(version);
