from enum import Enum

class TransactionType(str, Enum):
    TRANSFER = "transfer"
    PAYMENT = "payment"
    CASHOUT = "cashout"
    TOP_UP = "top_up"
    WITHDRAWAL = "withdrawal"
    REFUND = "refund"

class StatusType(str, Enum):
    SUCCESS = "success"
    FAILED = "failed"
    RESERVED = "reserved"

class DirectionType(str, Enum):
    IN = "in"
    OUT = "out"