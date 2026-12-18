from typing import Any, Literal

from pydantic import BaseModel

from .base import BaseEndpointConfig


class HiveTableConfig(BaseModel):
    name: str
    catalog: str | None = None
    database: str | None = None
    configs: dict[str, Any] | None = None


class HiveConfig(BaseEndpointConfig):
    type: Literal["hive"]
    tables: list[HiveTableConfig]

    def _get_table_conf(self, table_name: str) -> HiveTableConfig:
        table = next((item for item in self.tables if item.name == table_name), None)
        if table is None:
            raise ValueError(f"Table config for {table_name} not found.")

        return table

    def get_all_configs(self, table_name: str) -> dict[str, Any]:
        table_config = self._get_table_conf(table_name).configs or {}
        return {**(self.configs or {}), **table_config}
