from typing import Literal
from pathlib import Path

from pydantic import BaseModel, Field, PositiveInt
from pydantic_settings import (
    BaseSettings,
    PydanticBaseSettingsSource,
    SettingsConfigDict,
    YamlConfigSettingsSource
)

from src.common.enums.infra import ConnectionNames


CONFIG_DIR = Path(__file__).parents[2] / "config" / "config" / "rule.yaml"

BASE_CONFIG = dict(
    env_file=".env", 
    env_file_encoding="utf-8", 
    extra="ignore", 
    yaml_file_encoding="utf-8", 
    yaml_file=CONFIG_DIR
)

class VersionOverrideConfig(BaseModel):
    amount: PositiveInt
    velocity: PositiveInt
    device: PositiveInt
    ip_address: PositiveInt
    speed: PositiveInt


class RuleConfig(BaseModel):
    connection_name: ConnectionNames
    version: Literal["latest"] | PositiveInt = "latest"
    version_override: VersionOverrideConfig | None = None


class RuleSettings(BaseSettings):
    model_config = SettingsConfigDict(**BASE_CONFIG)

    rule: RuleConfig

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
    print(CONFIG_DIR)
    print(RuleSettings())