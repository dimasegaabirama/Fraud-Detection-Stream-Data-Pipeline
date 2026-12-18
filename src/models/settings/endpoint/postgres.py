from typing import Any, Literal

from pydantic import BaseModel, Field, model_validator

from .base import BaseEndpointConfig


class PostgresTableConfig(BaseModel):
    name: str
    database: str | None = None
    db_schema: str = Field("public", alias="schema")
    configs: dict[str, Any] | None = None


class PostgresConfig(BaseEndpointConfig):
    type: Literal["postgres"]
    tables: list[PostgresTableConfig]

    @model_validator(mode="after")
    def validate_cdc(self):
        tables_missing_slot = [
            table.name for table in self.tables if (table.configs or {}).get("slot.name") is None
        ]
        if self.mode == "cdc" and tables_missing_slot:
            raise ValueError(
                f"CDC mode requires slot.name for tables: {', '.join(tables_missing_slot)}."
            )

        return self

    def _get_table_conf(self, table_name: str) -> PostgresTableConfig:
        table = next((item for item in self.tables if item.name == table_name), None)
        if table is None:
            raise ValueError(f"Table config for {table_name} not found.")

        return table

    def get_all_configs(self, table_name: str) -> dict[str, Any]:
        table_config = self._get_table_conf(table_name).configs or {}
        return {**(self.configs or {}), **table_config}
