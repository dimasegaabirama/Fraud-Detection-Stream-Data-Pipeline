from typing import Literal

from pydantic_settings import BaseSettings, PydanticBaseSettingsSource, YamlConfigSettingsSource

from src.common.enums.infra import SinkName, SourceName

from .base import ENDPOINT_CONFIG, build_config
from .endpoint import EndpointConfig


class EndpointSettings(BaseSettings):
    model_config = build_config(ENDPOINT_CONFIG)

    source: dict[SourceName, EndpointConfig]
    sink: dict[SinkName, EndpointConfig]

    def get_config(self, key: Literal["sink", "source"], name: SourceName | SinkName, **kwargs) -> EndpointConfig:
        config_key = getattr(self, key)
        config = config_key.get(name)
        if config is None:
            raise ValueError(f"Config {key} for endpoint name {name} does not exist.")

        return config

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
