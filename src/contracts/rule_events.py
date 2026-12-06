import json

from pydantic import BaseModel, PositiveInt, field_validator
from pyflink.common import Row, Types
from pyflink.common.typeinfo import RowTypeInfo

from src.models.enums import RuleType, FraudType

class RuleEvent(BaseModel):
    rule_code: str
    name: FraudType
    rule_type: RuleType
    lookback_ms: int
    threshold: dict
    factors: dict
    metric: str
    version: PositiveInt
    is_active: bool

    @field_validator("name", "rule_type", mode="before")
    @classmethod
    def clean_str(cls, value):
        return value.strip().lower() if isinstance(value, str) else value


