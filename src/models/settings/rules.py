from typing import Literal

from pydantic import BaseModel, PositiveInt, Field

from src.models.settings.infra import PostgresSettings
from src.models.threshold import ThresholdLevelScore
from src.models.enums import Aggregation


class RulesDbConfig(PostgresSettings):
    db_schema: str = Field(alias="schema")
    slot_name: str
    publication: str
    tables: list[str]


class VersionOverrideConfig(BaseModel):
    amount: PositiveInt
    velocity: PositiveInt
    device: PositiveInt
    ip_address: PositiveInt
    speed: PositiveInt


class RulesSettings(BaseModel):
    db: RulesDbConfig
    version: Literal["latest"] | PositiveInt = "latest"
    version_override: VersionOverrideConfig | None = None

if __name__ == "__main__":
    pass