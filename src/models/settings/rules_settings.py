from typing import Literal

from pydantic import BaseModel, PositiveInt
from pydantic_settings import (
    BaseSettings,
    PydanticBaseSettingsSource,
    YamlConfigSettingsSource,
)

from src.common.enums.infra import ConnectionNames

from .base import RULE_CONFIG, build_config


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
    model_config = build_config(RULE_CONFIG)

    rule: RuleConfig

    def get_config(self, **kwargs) -> RuleConfig:
        return self.rule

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
