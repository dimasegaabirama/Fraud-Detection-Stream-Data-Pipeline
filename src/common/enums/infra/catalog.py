from enum import Enum


class SourceName(str, Enum):
    TRANSACTION = "transaction"
    RULES = "rules_cdc"


class SinkName(str, Enum):
    FACT_FRAUD = "fact_fraud"
    FRAUD_ALERT = "fraud_alert"


class KafkaTopicName(str, Enum):
    TRANSACTION = "transaction"
    FRAUD_ALERT = "fraud_alert"


class PostgresTableName(str, Enum):
    THRESHOLD_GROUP = "threshold_group"
    THRESHOLD_SET = "threshold_set"
    RULE_TYPE = "rule_type"
    FACTOR_SET = "factor_set"


class HiveTableName(str, Enum):
    FACT_FRAUD = "fact_fraud"