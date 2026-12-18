from typing import Any

from pydantic import BaseModel, Field

from src.common.enums.domain import RuleLevel, RuleName


class RuleResult(BaseModel):
    fraud_type: RuleName
    level: RuleLevel

    base_score: int = Field(ge=0)
    multiplier: float = Field(ge=0)
    contribution_score: int = Field(ge=0)

    observed_value: float = Field(ge=0)
    threshold_value: float = Field(ge=0)
    evidence: dict[str, Any]


RuleResults = dict[RuleName, RuleResult]
