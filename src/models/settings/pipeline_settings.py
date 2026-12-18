from typing import Any

from pydantic import BaseModel
from pydantic_settings import (
    BaseSettings,
    PydanticBaseSettingsSource,
    YamlConfigSettingsSource,
)
from src.common.enums.infra import PipelineName, ConnectionNames, ConnectionTypes

from .base import PIPELINE_CONFIG, build_config


class PipelineConfig(BaseModel):
    file_path: str
    configs: dict[str, Any]


class PipelineSettings(BaseSettings):
    model_config = build_config(PIPELINE_CONFIG)

    pipeline: dict[PipelineName, PipelineConfig]

    def get_config(self, name: PipelineName, **kwargs) -> PipelineConfig:
        config = self.pipeline.get(name)
        if not config:
            raise ValueError(f"Pipeline Name {name} does not exist.")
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
