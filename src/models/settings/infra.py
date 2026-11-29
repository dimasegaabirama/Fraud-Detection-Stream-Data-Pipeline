from typing import Any, Literal
from pydantic import BaseModel, Field, SecretStr, PositiveInt, PositiveFloat
from pydantic_settings import BaseSettings, SettingsConfigDict


class KafkaSettings(BaseSettings):
    version: str
    bootstrap_servers: str
    username: str
    password: SecretStr


class PostgresSettings(BaseModel):
    hostname: str
    port: int = Field(5432, ge=1, le=65535)
    username: str
    password: SecretStr
    database: str

    @property
    def url(self) -> SecretStr:
        return SecretStr(f"postgresql://{self.username}:{self.password.get_secret_value()}@{self.hostname}:{self.port}/{self.database}")


class HiveSettings(BaseModel):
    version: str
    hostname: str
    conf_dir: str
    warehouse_dir: str
    metastore_port: int = Field(9083, ge=1, le=65535)
    server_port: int = Field(10000, ge=1, le=65535)

    @property
    def metastore_url(self) -> str:
        return f"thrift://{self.hostname}:{self.metastore_port}"

    @property
    def server_url(self) -> str:
        return f"beeline://{self.hostname}:{self.server_port}"


class HadoopSettings(BaseModel):
    version: str
    hostname: str
    port: int = Field(9870, ge=1, le=65535)
    conf_dir: str

    @property
    def url(self):
        return f"hdfs://{self.hostname}:{self.port}"


class RedisConfig(BaseModel):
    max_connections: PositiveInt = 50
    socket_timeout: PositiveFloat = 5.0
    socket_connect_timeout: PositiveFloat = 5.0
    socket_keepalive: bool = True
    decode_responses: bool = True
    health_check_interval: int = Field(30, ge=0)
    protocol: Literal[2, 3] = 3

class RedisSettings(BaseModel):
    host: str
    port: int = Field(6379, ge=1, le=65535)
    db: int = Field(0, ge=0, le=15)
    username: str | None = None
    password: SecretStr | None = None
    ssl: bool = False
    configs: RedisConfig

    @property
    def url(self) -> SecretStr:
        scheme = "rediss" if self.ssl else "redis"
        auth = ""
        if self.password:
            pw = self.password.get_secret_value()
            user = self.username if self.username else ""
            auth = f"{user}:{pw}@"
        return SecretStr(f"{scheme}://{auth}{self.host}:{self.port}/{self.db}")