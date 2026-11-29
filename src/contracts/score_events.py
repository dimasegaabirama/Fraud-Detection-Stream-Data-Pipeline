from typing import Any, Annotated
from pydantic import BaseModel, Field, model_validator
from src.common.format import TIMESTAMP_FORMAT

from src.models.enums import FraudAction
from src.models.rules import RuleResults

from pyflink.common import Types, Row
from pyflink.common.typeinfo import RowTypeInfo

class ScoreResult(BaseModel):
    user_id: str
    rule_results: RuleResults
    final_score: float
    action: FraudAction
    event_timestamp: str
    detected_at: str
    
    @classmethod
    def row_type_info(cls) -> RowTypeInfo:
        field_names = [name for name, field in cls.model_fields.items()]
        field_types = [
            Types.STRING(),
            Types.STRING(),
            Types.FLOAT(),
            Types.STRING(),
            Types.STRING(),
            Types.STRING(),
        ]

        return Types.ROW_NAMED(
            field_names,
            field_types
        )

    def to_row(self):
        return Row(*self.model_dump().values())
    
if __name__ == "__main__":
    pass