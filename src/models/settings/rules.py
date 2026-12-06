from typing import Literal

from pydantic import BaseModel, Field, PositiveInt

from src.models.settings.infra import PostgresSettings


class RulesDbConfig(PostgresSettings):
    db_schema: str = Field(alias="schema")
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
