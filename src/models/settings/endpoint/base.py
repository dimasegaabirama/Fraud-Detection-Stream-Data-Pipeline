from pathlib import Path
from typing import Literal, Any
from src.common.enums.infra import ConnectionNames

from pydantic import BaseModel

CONFIG_DIR = Path(__file__).parents[3] / "config" / "config" / "endpoint.yaml"

BASE_CONFIG = dict(
    env_file=".env", 
    env_file_encoding="utf-8", 
    extra="ignore", 
    yaml_file_encoding="utf-8", 
    yaml_file=CONFIG_DIR
)


class BaseEndpointConfig(BaseModel):
    type: Literal["hive", "kafka", "postgres"]
    connection_name: ConnectionNames
    mode: Literal["cdc", "streaming", "append"]
    configs: dict[str, Any] | None = None