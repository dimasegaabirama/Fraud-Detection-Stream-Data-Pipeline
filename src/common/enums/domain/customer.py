from enum import Enum

class SegmentType(str, Enum):
    RETAIL = "retail"
    BUSINESS = "business"
    INDIVIDUAL = "individual"


class DeviceType(str, Enum):
    IOS = "ios"
    ANDROID = "android"
    WEB = "web"