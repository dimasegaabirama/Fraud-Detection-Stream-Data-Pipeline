from enum import Enum
from src.models.settings import ApiSettings, InfraSettings, EndpointSettings, RuleSettings

class ConfigType(str, Enum):
    API = "api"
    INFRA = "infra"
    ENDPOINT = "endpoint"
    RULE = "rule"