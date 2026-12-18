from pydantic import BaseModel, Field

from src.common.enums.infra import HadoopConnection


class HadoopConfig(BaseModel):
    version: str
    hostname: str
    port: int = Field(9870, ge=1, le=65535)

    @property
    def url(self) -> str:
        return f"hdfs://{self.hostname}:{self.port}"


class HadoopSettings(BaseModel):
    connections: dict[HadoopConnection, HadoopConfig]

    def get_connection(self, conn_name: HadoopConnection) -> HadoopConfig:
        connection = self.connections.get(conn_name)
        if connection is None:
            raise ValueError(f"Hadoop connection {conn_name} does not exist.")

        return connection
