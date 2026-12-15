from .base import BASE_CONFIG, BaseEndpointConfig
from typing import Literal, Any
from pydantic import BaseModel, PositiveInt, model_validator, Field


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
        table_slots = [config.configs.get("slot.name") for config in self.tables if config.configs.get("slot.name") == None]
        if self.mode == "cdc" and table_slots:
            raise ValueError(f"Slot for tables {','.join(table_slots)} must be required if config is CDC!")

        return self

    def _get_table_conf(self, table_name) -> PostgresTableConfig:
        topic = [table_config for table_config in self.tables if table_config.name == table_name]
        if not topic:
            raise ValueError(f"Table config for {table_name} not found !!")
        
        return topic[0]

    def get_all_configs(self, table_name):
        table_config = self._get_table_conf(table_name).configs or {}
        return {**self.configs, **table_config}

