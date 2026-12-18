from pydantic import BaseModel, Field, SecretStr
from pydantic_settings import (
    BaseSettings,
    PydanticBaseSettingsSource,
    YamlConfigSettingsSource,
)

from src.common.enums.infra import RedisConnection
from src.models.settings.base import INFRA_CONFIG, build_config


class RedisConfig(BaseSettings):
    model_config = build_config(INFRA_CONFIG, env_prefix="REDIS_")

    host: str = Field(validation_alias="hostname")
    port: int = Field(6379, ge=1, le=65535)
    db: int = Field(0, ge=0, le=15, validation_alias="database")
    username: str | None = None
    password: SecretStr | None = None
    ssl: bool = False
    configs: dict[str, str | int | float] | None = None

    @property
    def url(self) -> SecretStr:
        scheme = "rediss" if self.ssl else "redis"
        auth = ""
        if self.password:
            pw = self.password.get_secret_value()
            user = self.username if self.username else ""
            auth = f"{user}:{pw}@"
        return SecretStr(f"{scheme}://{auth}{self.host}:{self.port}/{self.db}")

    @classmethod
    def settings_customise_sources(
        cls,
        settings_cls: type[BaseSettings],
        init_settings: PydanticBaseSettingsSource,
        env_settings: PydanticBaseSettingsSource,
        dotenv_settings: PydanticBaseSettingsSource,
        file_secret_settings: PydanticBaseSettingsSource,
    ) -> tuple[PydanticBaseSettingsSource, ...]:
        return (
            init_settings,
            env_settings,
            dotenv_settings,
            YamlConfigSettingsSource(settings_cls),
            file_secret_settings,
        )


class RedisSettings(BaseModel):
    connections: dict[RedisConnection, RedisConfig]

    def get_connection(self, conn_name: RedisConnection):
        connection = self.connections.get(conn_name)
        if not connection:
            raise Exception(f"Redis Connection for {conn_name} doesn't exists.")

        return connection
