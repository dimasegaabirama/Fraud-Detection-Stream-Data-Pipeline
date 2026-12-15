from typing import Union
from enum import Enum


# CONNECTION COMMON
class KafkaConnection(str,Enum):
    TRANSACTION = "transaction"

class HadoopConnection(str, Enum):
    STORAGE_A = "storage_a"

class HiveConnection(str, Enum):
    FRAUD_DETECTION = "fraud_detection"

class PostgresConnection(str, Enum):
    RULES = "rules"
    HIVE_BACKEND = "hive_backend"

class RedisConnection(str, Enum):
    FRAUD_SERVICE = "fraud_service"


ConnectionNames = (
    KafkaConnection |
    HadoopConnection |
    HiveConnection |
    PostgresConnection |
    RedisConnection
)