from pydantic import BaseModel, Field
from pydantic_settings import (
    BaseSettings,
    PydanticBaseSettingsSource,
    YamlConfigSettingsSource,
)

from src.common.enums.infra import HiveConnection
from src.models.settings.base import INFRA_CONFIG, build_config


class HiveConfig(BaseSettings):
    model_config = build_config(INFRA_CONFIG, env_prefix="HIVE_")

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


class HiveSettings(BaseModel):
    connections: dict[HiveConnection, HiveConfig]

    def get_connection(self, conn_name: HiveConnection) -> HiveConfig:
        connection = self.connections.get(conn_name)
        if connection is None:
            raise ValueError(f"Hive connection {conn_name} does not exist.")

        return connection
