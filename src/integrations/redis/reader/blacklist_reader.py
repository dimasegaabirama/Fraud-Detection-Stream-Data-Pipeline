import logging
from logging import Logger
from typing import Any

from src.common.keys import TXN_BLACKLIST_KEY
from src.models.enums import BlacklistType

from src.config.settings import AppSettings
from src.integrations.redis import RedisClient

class BlacklistReader:

    def __init__(self, logger: Logger, settings: AppSettings, redis_client: RedisClient | None = None):
        self.logger = logger
        self.settings = settings

        self.redis_client = RedisClient(logger=logger, settings=settings) if redis_client is None else redis_client
        self.connection = redis_client.get_connection()

    def set_data(
        self,
        blacklist_type: BlacklistType,
        value: str,
        expire_ms: int | None = None
    ) -> list[Any]:
        blacklist_key = TXN_BLACKLIST_KEY.format(type=blacklist_type)
        return self.redis_client.set_data(
            key=blacklist_key, 
            value=value, 
            px=expire_ms
        )

    def get_data(
        self,
        blacklist_type: BlacklistType
    ) -> list[Any]:
        blacklist_key = TXN_BLACKLIST_KEY.format(type=blacklist_type)
        return self.redis_client.get_data(blacklist_key)

    def is_ip_address_blacklist(
            self,
            ip_address: str
    ) -> bool:
        ip_address_list = self.get_data(blacklist_type=BlacklistType.IP_ADDRESS)
        return ip_address in ip_address_list

    def is_user_id_blacklist(
            self,
            user_id: str
    ) -> bool:
        user_id_list = self.get_data(blacklist_type=BlacklistType.USER_ID)
        return user_id in user_id_list

    def is_blacklist(
            self,
            blacklist_type: BlacklistType,
            value: str
    ) -> bool:
        check = {
            BlacklistType.USER_ID : self.is_user_id_blacklist,
            BlacklistType.IP_ADDRESS : self.is_ip_address_blacklist
        }

        is_blacklist = check.get(blacklist_type)
        return is_blacklist(value) if is_blacklist is not None else False


if __name__ == "__main__":
    logger = logging.getLogger(__name__)
    settings = AppSettings()

    client_blacklist = BlacklistReader(logger=logger, settings=settings)
