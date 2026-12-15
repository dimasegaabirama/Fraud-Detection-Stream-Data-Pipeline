from .base import BASE_CONFIG, BaseEndpointConfig
from typing import Literal, Any
from pydantic import BaseModel, PositiveInt, model_validator


class HiveTableConfig(BaseModel):
    name: str
    catalog: str | None = None
    database: str | None = None
    configs: dict[str, Any] | None = None

class HiveConfig(BaseEndpointConfig):
    type: Literal["hive"] 
    tables: list[HiveTableConfig]

    def _get_table_conf(self, table_name) -> HiveTableConfig:
        table = [table_config for table_config in self.tables if table_config.name == table_name]
        if not table:
            raise ValueError(f"Table config for {table_name} not found !!")
        
        return table[0]

    def get_all_configs(self, table_name):
        table_config = self._get_table_conf(table_name).configs or {}
        return {**self.configs, **table_config}

if __name__ == "__main__":
    pass
    