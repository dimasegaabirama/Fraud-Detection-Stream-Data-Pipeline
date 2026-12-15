from .base import BASE_CONFIG

from pydantic import model_validator, SecretStr, Field
from pydantic_settings import (
    BaseSettings,
    SettingsConfigDict
)


class KafkaConfig(BaseSettings):
    model_config = SettingsConfigDict(**BASE_CONFIG, env_prefix="KAFKA_")

    version: str
    username: str
    password: SecretStr
    bootstrap_servers: str


class KafkaSettings(BaseSettings):
    model_config = SettingsConfigDict(**BASE_CONFIG)
    connections: dict[str, KafkaConfig]