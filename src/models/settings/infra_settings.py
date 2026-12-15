

from .infra import *
from .infra.base import BASE_CONFIG

from pydantic_settings import (
    BaseSettings,
    PydanticBaseSettingsSource,
    SettingsConfigDict,
    YamlConfigSettingsSource
)

class InfraSettings(BaseSettings):
    model_config = SettingsConfigDict(**BASE_CONFIG)

    hadoop: HadoopSettings
    kafka: KafkaSettings
    hive: HiveSettings
    postgres: PostgresSettings 
    redis: RedisSettings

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
    settings = InfraSettings()
    print(settings.redis)