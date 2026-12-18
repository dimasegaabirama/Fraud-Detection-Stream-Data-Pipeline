from pydantic import BaseModel, SecretStr
from pydantic_settings import (
    BaseSettings,
    PydanticBaseSettingsSource,
    YamlConfigSettingsSource,
)

from src.common.enums.infra import KafkaConnection
from src.models.settings.base import INFRA_CONFIG, build_config


class KafkaConfig(BaseSettings):
    model_config = build_config(INFRA_CONFIG, env_prefix="KAFKA_")

    version: str
    username: str
    password: SecretStr
    bootstrap_servers: str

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


class KafkaSettings(BaseModel):
    connections: dict[KafkaConnection, KafkaConfig]

    def get_connection(self, conn_name: KafkaConnection) -> KafkaConfig:
        connection = self.connections.get(conn_name)
        if connection is None:
            raise ValueError(f"Kafka connection {conn_name} does not exist.")

        return connection
