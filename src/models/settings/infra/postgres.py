from pydantic import BaseModel, Field, SecretStr
from pydantic_settings import (
    BaseSettings,
    PydanticBaseSettingsSource,
    YamlConfigSettingsSource,
)

from src.common.enums.infra import PostgresConnection
from src.models.settings.base import INFRA_CONFIG, build_config


class BaseConnection(BaseSettings):
    hostname: str
    database: str
    username: str
    password: SecretStr
    port: int = Field(default=5432, ge=1, le=65535)

    @classmethod
    def settings_customise_sources(
        cls,
        settings_cls: type[BaseSettings],
        init_settings: PydanticBaseSettingsSource,
        env_settings: PydanticBaseSettingsSource,
        dotenv_settings: PydanticBaseSettingsSource,
        file_secret_settings: PydanticBaseSettingsSource,
    ) -> tuple[PydanticBaseSettingsSource, ...]:
        return (
            init_settings,
            env_settings,
            dotenv_settings,
            YamlConfigSettingsSource(settings_cls),
            file_secret_settings,
        )


class HiveConnection(BaseConnection):
    model_config = build_config(INFRA_CONFIG, env_prefix="HIVE_BACKEND_")


class RulesConnection(BaseConnection):
    model_config = build_config(INFRA_CONFIG, env_prefix="RULES_")


class PostgresConfig(BaseModel):
    hive_backend: HiveConnection = Field(default_factory=HiveConnection)

    rules: RulesConnection = Field(default_factory=RulesConnection)


class PostgresSettings(BaseModel):
    connections: PostgresConfig

    def get_connection(self, conn_name: PostgresConnection) -> HiveConnection | RulesConnection:
        connection = getattr(self.connections, conn_name.value, None)
        if connection is None:
            raise ValueError(f"Postgres connection {conn_name} does not exist.")

        return connection
