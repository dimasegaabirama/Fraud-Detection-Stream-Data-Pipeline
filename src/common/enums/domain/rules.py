from enum import Enum


class RuleName(str, Enum):
    AMOUNT = "amount"
    DEVICE = "device"
    IP_ADDRESS = "ip_address"
    SPEED = "speed"
    VELOCITY = "velocity"


class RuleAction(str, Enum):
    ALLOW = "allow"
    OTP = "otp"
    BLACKLIST = "blacklist"
    REVIEW = "review"


class RuleLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    NONE = "none"


class RuleType(str, Enum):
    SINGLE = "single"
    ROLLING = "rolling"
    STD = "std"
    SHARED = "shared"
    STRICT = "strict"

    
class BlacklistType(str, Enum):
    USER_ID = "user_id"
    IP_ADDRESS = "ip_address"

