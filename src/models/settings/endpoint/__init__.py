from typing import Annotated

from pydantic import Field

from .hive import HiveConfig
from .kafka import KafkaConfig
from .postgres import PostgresConfig

EndpointConfig = Annotated[HiveConfig | KafkaConfig | PostgresConfig, Field(discriminator="type")]

__all__ = ["EndpointConfig", "HiveConfig", "KafkaConfig", "PostgresConfig"]
