from .base import BASE_CONFIG

from pydantic import Field, SecretStr, BaseModel
from pydantic_settings import (
    BaseSettings,
    SettingsConfigDict
)


class RedisConfig(BaseSettings):
    model_config = SettingsConfigDict(**BASE_CONFIG, env_prefix="REDIS_")
    
    host: str = Field(validation_alias="hostname")
    port: int = Field(6379, ge=1, le=65535)
    db: int = Field(0, ge=0, le=15, validation_alias="database")
    username: str | None = None
    password: SecretStr | None = None
    ssl: bool = False
    configs: dict[str, str | int | float]

    @property
    def url(self) -> SecretStr:
        scheme = "rediss" if self.ssl else "redis"
        auth = ""
        if self.password:
            pw = self.password.get_secret_value()
            user = self.username if self.username else ""
            auth = f"{user}:{pw}@"
        return SecretStr(f"{scheme}://{auth}{self.host}:{self.port}/{self.db}")

class RedisSettings(BaseSettings):
    model_config = SettingsConfigDict(**BASE_CONFIG)
    connections: dict[str, RedisConfig]
    