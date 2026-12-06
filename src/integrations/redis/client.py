import logging
from contextlib import contextmanager
from logging import Logger
from typing import Any

import redis
from redis.connection import ConnectionPool
from src.config.settings import AppSettings


class RedisClient:
    _instance = None
    _pool = None
    _client = None

    _logger = None

    def __new__(cls, logger: Logger, settings: AppSettings):

        if cls._logger is None:
            cls._logger = logger

        if cls._instance is None:
            cls._logger.info("Creating RedisClient instance...")
            cls._instance = super().__new__(cls)

        if cls._pool is None:
            cls._logger.info("Establishing Redis connection pool...")

            cls._pool = ConnectionPool(
                host=settings.redis.host,
                port=settings.redis.port,
                db=settings.redis.db,
                username=settings.redis.username,
                password=settings.redis.password.get_secret_value()
                if settings.redis.password
                else None,
                **settings.redis.configs.model_dump(),
            )

        if cls._client is None:
            cls._logger.info("Creating Redis client...")
            cls._client = redis.Redis(connection_pool=cls._pool)

        return cls._instance

    @classmethod
    def set_connection_pool(cls, pool: ConnectionPool):
        if cls._pool is not None:
            cls._pool.disconnect()

        cls._pool = pool
        cls._client = redis.Redis(connection_pool=pool)
        cls._logger.info("Redis connection pool has been set.")

    @classmethod
    def get_connection(cls) -> redis.Redis:
        if cls._client is None:
            raise Exception("Redis connection is not established.")
        return cls._client

    @classmethod
    def close_connection(cls):
        cls._logger.info("Closing Redis connection...")

        if cls._client is not None:
            cls._client.close()
        if cls._pool is not None:
            cls._pool.disconnect()

        cls._client = None
        cls._pool = None
        cls._instance = None

        cls._logger.info("Redis connection closed.")

    def get_data(self, key) -> Any | None:
        try:
            pipe = self.get_connection().pipeline()
            pipe.get(key)
            return pipe.execute()
        except Exception as e:
            raise RuntimeError("Error to get redis data") from e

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
        try:
            pipe = self.get_connection().pipeline()
            pipe.set(name=key, value=value, ex=ex, px=px, nx=nx, xx=xx, keepttl=keepttl)
            return pipe.execute()
        except Exception as e:
            raise RuntimeError("Error to set redis data") from e

    @contextmanager
    def redis_session(self):
        try:
            yield self.get_connection()
        except Exception:
            raise
        finally:
            self.close_connection()


if __name__ == "__main__":
    logger = logging.getLogger(__name__)
    settings = AppSettings()
    client = RedisClient(logger=logger, settings=settings)

    print(client.get_connection().ping())
