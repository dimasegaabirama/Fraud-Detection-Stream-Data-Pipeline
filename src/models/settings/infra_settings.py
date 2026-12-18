from pydantic_settings import (
    BaseSettings,
    PydanticBaseSettingsSource,
    YamlConfigSettingsSource,
)

from src.common.enums.infra import ConnectionNames, ConnectionTypes

from .base import INFRA_CONFIG, build_config
from .infra import (
    HadoopSettings, 
    HiveSettings, 
    KafkaSettings, 
    PostgresSettings, 
    RedisSettings
)


class InfraSettings(BaseSettings):
    model_config = build_config(INFRA_CONFIG)

    hadoop: HadoopSettings
    kafka: KafkaSettings
    hive: HiveSettings
    postgres: PostgresSettings
    redis: RedisSettings

    def get_config(self, key: ConnectionTypes, name: ConnectionNames, **kwargs):
        config_key = getattr(self, key)
        return config_key.get_connection(name)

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

if __name__ == "__main__":
    from src.common.enums.infra import HadoopConnection, HiveConnection
    hadoop = InfraSettings().get_config(ConnectionTypes.HIVE, HadoopConnection.STORAGE_A)
    print(hadoop)