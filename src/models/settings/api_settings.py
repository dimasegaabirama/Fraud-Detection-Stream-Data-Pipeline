from typing import Any

from pydantic import BaseModel
from pydantic_settings import BaseSettings, PydanticBaseSettingsSource, YamlConfigSettingsSource

from src.common.enums.infra import ApiName

from .base import API_CONFIG, build_config


class ApiConfig(BaseModel):
    version: str
    path: str
    urls: list[str]
    configs: dict[str, Any] | None = None


class ApiSettings(BaseSettings):
    model_config = build_config(API_CONFIG)
    api: dict[ApiName, ApiConfig]

    def get_config(self, name: ApiName, **kwargs) -> ApiConfig:
        config = self.api.get(name)
        if not config:
            raise ValueError(f"Api Name {name} does not exist.")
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
