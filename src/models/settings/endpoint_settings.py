from typing import Annotated

from .endpoint import HiveConfig, KafkaConfig, PostgresConfig
from .endpoint.base import BASE_CONFIG

from pydantic import Field
from pydantic_settings import (
    BaseSettings,
    PydanticBaseSettingsSource,
    SettingsConfigDict,
    YamlConfigSettingsSource
)


EndpointConfig = Annotated[HiveConfig | KafkaConfig | PostgresConfig, Field(discriminator="type")]

class EndpointSettings(BaseSettings):
    model_config = SettingsConfigDict(**BASE_CONFIG)

    source: dict[str, EndpointConfig]
    sink: dict[str, EndpointConfig]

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

    from src.common.resources import SinkName, HiveTableName, KafkaTopic

    endpoint_settings = EndpointSettings()

    sink_name = "fact_fraud"
    config = endpoint_settings.sink.get("fact_fraud")
    print(config.get_all_configs(KafkaTopic.TRANSACTION.value))