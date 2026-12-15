from .base import BASE_CONFIG

from pydantic import Field
from pydantic_settings import (
    BaseSettings,
    SettingsConfigDict
)


class HadoopConfig(BaseSettings):
    model_config = SettingsConfigDict(**BASE_CONFIG, env_prefix="HADOOP_")

    version: str
    hostname: str
    port: int = Field(9870, ge=1, le=65535)

    @property
    def url(self):
        return f"hdfs://{self.hostname}:{self.port}"


class HadoopSettings(BaseSettings):
    model_config = SettingsConfigDict(**BASE_CONFIG)
    connections: dict[str, HadoopConfig]