from typing import Any, Literal

from pydantic import BaseModel

from src.common.enums.infra import ConnectionNames


class BaseEndpointConfig(BaseModel):
    type: Literal["hive", "kafka", "postgres"]
    connection_name: ConnectionNames
    mode: Literal["cdc", "streaming", "append"]
    configs: dict[str, Any] | None = None
