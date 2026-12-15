from typing import Any
from pydantic import BaseModel, Field


class ApiConfig(BaseModel):
    version: str
    path: str
    urls: list[str]
    configs: dict[str, Any] | None = None


ApiSettings = dict[str, ApiConfig]
