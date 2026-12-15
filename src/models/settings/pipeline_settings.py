from typing import Any
from pathlib import Path

from pydantic import BaseModel, Field, PositiveInt
from pydantic_settings import (
    BaseSettings,
    PydanticBaseSettingsSource,
    SettingsConfigDict,
    YamlConfigSettingsSource
)


CONFIG_DIR = Path(__file__).parents[2] / "config" / "config" / "pipeline.yaml"

BASE_CONFIG = dict(
    env_file=".env", 
    env_file_encoding="utf-8", 
    extra="ignore", 
    yaml_file_encoding="utf-8", 
    yaml_file=CONFIG_DIR
)


class PipelineConfig(BaseModel):
    file_path: str
    configs: dict[str, Any]

class PipelineSettings(BaseSettings):
    model_config = SettingsConfigDict(**BASE_CONFIG)

    pipeline: dict[str, PipelineConfig]
    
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