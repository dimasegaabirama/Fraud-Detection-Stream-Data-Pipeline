INSERT INTO threshold_group (threshold_code, name, description) VALUES
 ('THR001', 'AMOUNT',   'Transaction amount (USD)'),
 ('THR002', 'DEVICE',   'Devices per user / users per device'),
 ('THR003', 'IP',       'Distinct IP addresses per user'),
 ('THR004', 'SPEED',    'Impossible travel (km/h)'),
 ('THR005', 'VELOCITY', 'Transaction count per time window');

INSERT INTO rule_type (rule_type, description) VALUES
 ('SINGLE',  'Single transaction'),
 ('ROLLING', 'Accumulated within lookback window'),
 ('STD',     'Standard'),
 ('SHARED',  'Reverse view: one device used by many users'),
 ('STRICT',  'Stricter variant');

INSERT INTO threshold_set
 (threshold_code, rule_type, lookback_ms, bucket_ms,
  low_value, low_score, medium_value, medium_score, high_value, high_score) VALUES
 ('THR001', 'SINGLE',  86400000, 60000,   300, 10,  1500, 30,  6000, 50),
 ('THR001', 'ROLLING', 86400000, 60000,   600, 10,  3000, 30, 12500, 50),
 ('THR002', 'STD',     3600000,  60000,     2, 10,     3, 30,     5, 50),
 ('THR002', 'SHARED',  86400000, 300000,    3, 15,     5, 35,    10, 60),
 ('THR003', 'STD',     600000,   30000,     3, 10,     5, 30,     8, 50),
 ('THR004', 'STD',     NULL,     NULL,    250, 10,   500, 30,   900, 50),
 ('THR005', 'STD',     60000,    5000,      4, 10,     8, 30,    15, 50),
 ('THR005', 'STRICT',  60000,    5000,      3, 20,     5, 45,     8, 70);

INSERT INTO factor_set (factor_code, name, factors) VALUES
 ('FAC001', 'AMOUNT_FACTOR',   '{"direction":{"in":1.2},"segment":{"business":3.0,"premium":2.0},"transaction_type":{"refund":0.8,"cashout":0.8,"withdrawal":0.8}}'),
 ('FAC002', 'DEVICE_FACTOR',   '{"direction":{"in":1.2},"segment":{"business":1.5},"transaction_type":{"refund":0.8,"cashout":0.8,"withdrawal":0.8}}'),
 ('FAC003', 'IP_FACTOR',       '{"segment":{"business":1.5},"transaction_type":{"cashout":0.8,"withdrawal":0.8,"transfer":0.9,"refund":1.1,"top_up":1.1}}'),
 ('FAC004', 'SPEED_FACTOR',    '{"segment":{"business":1.2,"retail":1.1}}'),
 ('FAC005', 'VELOCITY_FACTOR', '{"direction":{"out":0.9},"segment":{"business":1.5},"transaction_type":{"cashout":0.8,"withdrawal":0.8,"transfer":0.9,"payment":1.2,"top_up":1.2}}');

INSERT INTO rule_config
 (rule_code, name, threshold_code, rule_type, factor_code, metric, score_group) VALUES
 ('RUL001', 'AMOUNT_SINGLE',   'THR001', 'SINGLE',  'FAC001', 'amount_usd',               'AMOUNT'),
 ('RUL002', 'AMOUNT_ROLLING',  'THR001', 'ROLLING', 'FAC001', 'sum_amount_usd',           'AMOUNT'),
 ('RUL003', 'DEVICE_STD',      'THR002', 'STD',     'FAC002', 'distinct_device_per_user', 'DEVICE'),
 ('RUL004', 'DEVICE_SHARED',   'THR002', 'SHARED',  'FAC002', 'distinct_user_per_device', 'SHARED_DEVICE'),
 ('RUL005', 'IP_STD',          'THR003', 'STD',     'FAC003', 'distinct_ip_per_user',     'IP'),
 ('RUL006', 'SPEED_STD',       'THR004', 'STD',     'FAC004', 'speed_kmh',                'SPEED'),
 ('RUL007', 'VELOCITY_STD',    'THR005', 'STD',     'FAC005', 'txn_count',                'VELOCITY'),
 ('RUL008', 'VELOCITY_STRICT', 'THR005', 'STRICT',  'FAC005', 'txn_count',                'VELOCITY');

INSERT INTO action_set (action_code, action_name, min_score, severity, description) VALUES
 ('ACT001', 'allow',      0, 1, 'Pass'),
 ('ACT002', 'otp',       20, 2, 'Require additional verification'),
 ('ACT003', 'review',    50, 3, 'Hold transaction for manual review'),
 ('ACT004', 'blacklist', 80, 4, 'Block user/device');