import logging
from logging import Logger
from contextlib import contextmanager
from typing import Any

import redis
from redis.connection import ConnectionPool

from src.config.settings import AppSettings
from copy import deepcopy


class RedisClient:
    _pool = None

    def __init__(self, logger: Logger, settings: AppSettings):
        self.logger = logger or logging.getLogger(__name__)
        self.settings = settings.redis

        if not RedisClient._pool:
            RedisClient._pool = self._create_connection_pool()

        self.conn = redis.Redis(connection_pool=self._pool)

    def _create_connection_pool(self):
        settings = self.settings
        configs = self.settings.configs.model_dump()

        return ConnectionPool(
            host=settings.host, 
            port=settings.port, 
            db=settings.db,
            username=settings.username,
            password=settings.password.get_secret_value() if settings.password else None,
            **configs
        )

    def get_data(self, key) -> Any | None:
        return self.conn.get(key)

    def set_data(
        self,
        key: Any,
        value: Any,
        ex: Any | None = None,
        px: Any | None = None,
        nx: bool = False,
        xx: bool = False,
        keepttl: bool = False,
    ) -> Any | None:
        return self.conn.set(key, value, ex=ex, px=px, nx=nx, xx=xx, keepttl=keepttl)

    @contextmanager
    def redis_session(self):
        try:
            yield self.conn
        except Exception:
            raise
        finally:
            self.conn.close()

if __name__ == "__main__":
    logger = logging.getLogger(__name__)
    settings = AppSettings()
    client = RedisClient(logger=logger, settings=settings)

    print(client.conn.ping())