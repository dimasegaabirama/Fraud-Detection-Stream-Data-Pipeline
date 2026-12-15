from enum import Enum
from pathlib import Path
import logging
from logging import Logger

from pydantic import model_validator
from pydantic_settings import (
    BaseSettings,
    PydanticBaseSettingsSource,
    SettingsConfigDict,
    YamlConfigSettingsSource,
)

from src.models.settings import ApiSettings, InfraSettings, EndpointSettings, RuleSettings
from .enums import ConfigType


ConfigSettings = ApiSettings | InfraSettings | EndpointSettings | RuleSettings

class AppSettings:

    _config: dict[ConfigType, type[ConfigSettings]] = {}

    _instance = None

    def __new__(cls, logger: Logger):
        if cls._instance is None:
            logger.info("Initialize Settings instance...")
            cls._instance = super().__new__(cls)

            cls._config = {
                ConfigType.INFRA: InfraSettings,
                ConfigType.API: ApiSettings,
                ConfigType.ENDPOINT: EndpointSettings,
                ConfigType.RULE: RuleSettings,
            }

        return cls._instance

    def __init__(self, logger: Logger):
        self.logger = logger

    @classmethod
    def set_config(
        cls,
        config_type: ConfigType,
        config_settings: type[ConfigSettings]
    ) -> None:
        cls._config[config_type] = config_settings

    @classmethod
    def get_config(
        cls,
        config_type: ConfigType
    ) -> ConfigSettings:

        config_settings = cls._config.get(config_type)

        if config_settings is None:
            raise ValueError(
                f"Config type {config_type} doesn't exist"
            )

        return config_settings()


if __name__ == "__main__":
    logger = logging.getLogger(__name__)
    settings = AppSettings(logger=logger)
    print(settings.get_config(ConfigType.RULE))
