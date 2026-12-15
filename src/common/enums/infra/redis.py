from enum import Enum

class RedisKey(str, Enum):
    EXCHANGE_RATE_KEY = "exchange_rate:{base_currency}"
    BLACKLIST_KEY = "blacklist:{blacklist_type}"