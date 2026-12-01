CREATE TABLE threshold_group (
    threshold_code VARCHAR(6) PRIMARY KEY CHECK (threshold_code ~ '^THR[0-9]{3}$'),
    name           VARCHAR(50) NOT NULL UNIQUE,
    description    TEXT
);

CREATE TABLE rule_type (
    rule_type   VARCHAR(20) PRIMARY KEY CHECK (rule_type ~ '^[A-Z_]+$'),
    description TEXT
);

CREATE TABLE threshold_set (
    threshold_code VARCHAR(6)  NOT NULL REFERENCES threshold_group(threshold_code),
    rule_type      VARCHAR(20) NOT NULL REFERENCES rule_type(rule_type),
    lookback_ms    BIGINT,
    bucket_ms      BIGINT,
    low_value      NUMERIC(18,4) NOT NULL,
    low_score      INT NOT NULL,
    medium_value   NUMERIC(18,4) NOT NULL,
    medium_score   INT NOT NULL,
    high_value     NUMERIC(18,4) NOT NULL,
    high_score     INT NOT NULL,
    PRIMARY KEY (threshold_code, rule_type),
    CHECK (low_value < medium_value AND medium_value < high_value),
    CHECK (low_score <= medium_score AND medium_score <= high_score),
    CHECK (lookback_ms IS NULL OR lookback_ms > 0),
    CHECK (bucket_ms   IS NULL OR bucket_ms   > 0),
    CHECK (lookback_ms IS NULL OR bucket_ms IS NULL OR bucket_ms <= lookback_ms)
);

CREATE TABLE factor_set (
    factor_code VARCHAR(6) PRIMARY KEY CHECK (factor_code ~ '^FAC[0-9]{3}$'),
    name        VARCHAR(50) NOT NULL UNIQUE,
    factors     JSONB NOT NULL DEFAULT '{}'::jsonb,
    CHECK (jsonb_typeof(factors) = 'object')
);

CREATE TABLE rule_config (
    rule_code      VARCHAR(6)  PRIMARY KEY CHECK (rule_code ~ '^RUL[0-9]{3}$'),
    name           VARCHAR(50) NOT NULL UNIQUE,
    threshold_code VARCHAR(6)  NOT NULL,
    rule_type      VARCHAR(20) NOT NULL,
    factor_code    VARCHAR(6)  NOT NULL REFERENCES factor_set(factor_code),
    metric         VARCHAR(50) NOT NULL,
    score_group    VARCHAR(50) NOT NULL CHECK (score_group ~ '^[A-Z_]+$'),
    is_active      BOOLEAN NOT NULL DEFAULT TRUE,
    version        INT NOT NULL DEFAULT 1,
    updated_by     VARCHAR(100),
    updated_at     TIMESTAMPTZ NOT NULL DEFAULT now(),
    FOREIGN KEY (threshold_code, rule_type)
        REFERENCES threshold_set(threshold_code, rule_type),
    UNIQUE (threshold_code, rule_type)
);

CREATE TABLE action_set (
    action_code VARCHAR(6) PRIMARY KEY CHECK (action_code ~ '^ACT[0-9]{3}$'),
    action_name VARCHAR(20) NOT NULL UNIQUE
                CHECK (action_name IN ('allow','otp','review','blacklist')),
    min_score   INT NOT NULL UNIQUE CHECK (min_score >= 0),
    severity    INT NOT NULL UNIQUE,
    description TEXT
);