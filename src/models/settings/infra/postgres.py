from .base import BASE_CONFIG

from pydantic import SecretStr, Field, AliasChoices
from pydantic_settings import (
    BaseSettings,
    SettingsConfigDict
)


class BaseConnection(BaseSettings):
    hostname: str
    database: str
    username: str
    password: SecretStr
    port: int = Field(default=5432, ge=1, le=65535)


class HiveConnection(BaseConnection):
    model_config = SettingsConfigDict(
        **BASE_CONFIG,
        env_prefix="HIVE_BACKEND_"
    )


class RulesConnection(BaseConnection):
    model_config = SettingsConfigDict(
        **BASE_CONFIG,
        env_prefix="RULES_"
    )


class PostgresConfig(BaseSettings):
    hive_backend: HiveConnection = Field(
        default_factory=HiveConnection
    )

    rules_cdc: RulesConnection = Field(
        default_factory=RulesConnection
    )

class PostgresSettings(BaseSettings):
    model_config = SettingsConfigDict(**BASE_CONFIG)
    connections: PostgresConfig