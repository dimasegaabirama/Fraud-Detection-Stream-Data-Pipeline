from pydantic import BaseModel

from src.contracts.raw_events import Transaction

from pyflink.common import Types, Row
from pyflink.common.typeinfo import RowTypeInfo

class BaseSideEvent(BaseModel):
    info: str
    reason: str | None = None
    value: dict

    @classmethod
    def row_type_info(cls) -> RowTypeInfo:
        field_names = [name for name, field in cls.model_fields.items()]
        field_types = [
            Types.STRING(),
            Types.STRING(),
            Types.PICKLED_BYTE_ARRAY()
        ]

        return Types.ROW_NAMED(
            field_names,
            field_types    
        )

    def to_row(self):
        return Row(*self.model_dump().values())

class DeadLetterEvent(BaseSideEvent):
    info: str = "Error"

class DuplicateEvent(BaseSideEvent):
    info: str = "Duplicate"

class BlacklistEvent(BaseSideEvent):
    info: str = "Blacklist"

if __name__ == "__main__":
    pass