from .base import BASE_CONFIG

from pydantic import Field
from pydantic_settings import (
    BaseSettings,
    SettingsConfigDict
)

class HiveConfig(BaseSettings):
    model_config = SettingsConfigDict(**BASE_CONFIG, env_prefix="HIVE_")

    version: str
    hostname: str
    metastore_port: int = Field(9083, ge=1, le=65535)
    server_port: int = Field(10000, ge=1, le=65535)

    @property
    def metastore_url(self) -> str:
        return f"thrift://{self.hostname}:{self.metastore_port}"

    @property
    def server_url(self) -> str:
        return f"beeline://{self.hostname}:{self.server_port}"


class HiveSettings(BaseSettings):
    model_config = SettingsConfigDict(**BASE_CONFIG)
    connections: dict[str, HiveConfig]

