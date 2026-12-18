import logging
from logging import Logger
from typing import ClassVar, Any

from src.common.enums.infra import *
from src.models.settings import (
    ApiSettings, 
    EndpointSettings, 
    InfraSettings, 
    RuleSettings, 
    PipelineSettings
)


ConfigSettings = ApiSettings | InfraSettings | EndpointSettings | RuleSettings | PipelineSettings

class AppSettings:

    _instance: ClassVar[Any | None] = None
    _config: ClassVar[dict[ResourceTypes, Any]] = {
        ResourceTypes.INFRA: InfraSettings,
        ResourceTypes.API: ApiSettings,
        ResourceTypes.ENDPOINT: EndpointSettings,
        ResourceTypes.RULE: RuleSettings,
        ResourceTypes.PIPELINE: PipelineSettings
    }

    def __new__(cls, logger: Logger):
        if cls._instance is None:
            cls._instance = super().__new__(cls)

        return cls._instance

    def __init__(self, logger: Logger):
        if getattr(self, "_initialized", False):
            self._logger.info("Reusing existing AppSettings")
            return

        self._logger = logger
        self._initialized = True
        self._logger.info("Initializing AppSettings")

    def get_config(
        self,
        resource_type: ResourceTypes,
        name: ResourceNames | None = None,
        key: str | ConnectionNames | None = None
    ) -> ConfigSettings:

        config_settings = self._config.get(resource_type, None)
        if config_settings is None:
            raise Exception(
                f"Resource type {resource_type} doesn't exist"
            )

        return config_settings().get_config(key=key, name=name)


if __name__ == "__main__":
    logger = logging.getLogger(__name__)

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(name)s | %(levelname)s | %(message)s"
    )

    settings = AppSettings(logger)
    config = settings.get_config(ResourceTypes.API, ApiName.EXCHANGE_RATE)
    print(config)

