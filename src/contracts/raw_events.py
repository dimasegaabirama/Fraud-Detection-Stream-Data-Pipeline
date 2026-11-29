from decimal import Decimal

from pydantic import BaseModel, Field

from pyflink.common import Types, Row
from pyflink.common.typeinfo import RowTypeInfo

class Transaction(BaseModel):
    event_id: str
    transaction_id: str
    user_id: str
    amount: Decimal = Field(gt=Decimal("0.00"))
    currency: str
    segment: str
    transaction_type: str
    direction: str
    sender_account: str
    receiver_account: str
    merchant_id: str | None = None
    ip_address: str
    device_id: str
    device_type: str
    latitude: float
    longitude: float
    status: str
    event_timestamp: str

    @classmethod
    def row_type_info(cls) -> RowTypeInfo:
        field_names = [name for name, field in cls.model_fields.items()]
        field_types = [
            Types.STRING(),
            Types.STRING(),
            Types.STRING(),
            Types.BIG_DEC(),
            Types.STRING(),
            Types.STRING(),
            Types.STRING(),
            Types.STRING(),
            Types.STRING(),
            Types.STRING(),
            Types.STRING(),
            Types.STRING(),
            Types.STRING(),
            Types.STRING(),
            Types.DOUBLE(),
            Types.DOUBLE(),
            Types.STRING(),
            Types.STRING(),
            Types.STRING()
        ]

        return Types.ROW_NAMED(
            field_names,
            field_types
        )

    def to_row(self):
        return Row(*self.model_dump().values())