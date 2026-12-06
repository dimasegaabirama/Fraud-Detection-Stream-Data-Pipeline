ALTER SYSTEM SET wal_level = 'logical';
ALTER SYSTEM SET max_replication_slots = 10;
ALTER SYSTEM SET max_wal_senders = 10;

CREATE TABLE threshold_group (
    threshold_code VARCHAR(6) PRIMARY KEY CHECK (threshold_code ~ '^THR[0-9]{3}$'),
    name           VARCHAR(50) NOT NULL UNIQUE,
    description    TEXT
);

CREATE TABLE rule_type (
    rule_type_code VARCHAR(10) PRIMARY KEY CHECK (rule_type_code ~ '^RT[0-9]{3}$'),
    rule_type      VARCHAR(20) NOT NULL UNIQUE CHECK (rule_type ~ '^[A-Z_]+$'),
    description    TEXT
);

CREATE TABLE threshold_set (
    threshold_set_code VARCHAR(17) GENERATED ALWAYS AS (threshold_code || '-' || rule_type_code) STORED PRIMARY KEY,
    threshold_code     VARCHAR(6)  NOT NULL REFERENCES threshold_group (threshold_code),
    rule_type_code     VARCHAR(10) NOT NULL REFERENCES rule_type (rule_type_code),
    lookback_ms        BIGINT,
    low_value          NUMERIC  NOT NULL,
    low_score          SMALLINT NOT NULL,
    medium_value       NUMERIC  NOT NULL,
    medium_score       SMALLINT NOT NULL,
    high_value         NUMERIC  NOT NULL,
    high_score         SMALLINT NOT NULL,
    UNIQUE (threshold_code, rule_type_code),
    CHECK (low_value < medium_value AND medium_value < high_value),
    CHECK (low_score < medium_score AND medium_score < high_score)
);

CREATE TABLE factor_set (
    factor_code     VARCHAR(6) PRIMARY KEY CHECK (factor_code ~ '^FAC[0-9]{3}$'),
    threshold_code  VARCHAR(50) NOT NULL REFERENCES threshold_group (threshold_code),
    factors         JSONB NOT NULL DEFAULT '{}'::jsonb,
    CHECK (jsonb_typeof(factors) = 'object')
);

CREATE TABLE rule_config (
    rule_code          VARCHAR(6)  PRIMARY KEY CHECK (rule_code ~ '^RUL[0-9]{3}$'),
    name               VARCHAR(50) NOT NULL UNIQUE,
    threshold_set_code VARCHAR(17) NOT NULL UNIQUE
                       REFERENCES threshold_set (threshold_set_code),
    factor_code        VARCHAR(6)  NOT NULL
                       REFERENCES factor_set (factor_code),
    metric             VARCHAR(50) NOT NULL,
    score_group        VARCHAR(50) NOT NULL CHECK (score_group ~ '^[A-Z_]+$'),
    is_active          BOOLEAN NOT NULL DEFAULT TRUE,
    version            INT NOT NULL DEFAULT 1,
    updated_by         VARCHAR(100),
    updated_at         TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE action_set (
    action_code VARCHAR(6) PRIMARY KEY CHECK (action_code ~ '^ACT[0-9]{3}$'),
    action_name VARCHAR(20) NOT NULL UNIQUE
                CHECK (action_name IN ('allow','otp','review','blacklist')),
    min_score   INT NOT NULL UNIQUE CHECK (min_score >= 0),
    severity    INT NOT NULL UNIQUE,
    description TEXT
);

ALTER TABLE threshold_group REPLICA IDENTITY FULL;
ALTER TABLE rule_type       REPLICA IDENTITY FULL;
ALTER TABLE threshold_set   REPLICA IDENTITY FULL;
ALTER TABLE factor_set      REPLICA IDENTITY FULL;
ALTER TABLE rule_config     REPLICA IDENTITY FULL;
ALTER TABLE action_set      REPLICA IDENTITY FULL;