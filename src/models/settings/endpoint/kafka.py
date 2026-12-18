from typing import Any, Literal

from pydantic import BaseModel

from .base import BaseEndpointConfig


class KafkaTopicConfig(BaseModel):
    name: str
    startup_mode: Literal[
        "earliest-offset", "latest-offset", "group-offsets", "timestamp", "specific-offsets"
    ] = "group-offsets"
    configs: dict[str, Any]


class KafkaConfig(BaseEndpointConfig):
    type: Literal["kafka"]
    topics: list[KafkaTopicConfig]

    def _get_topic_conf(self, topic_name: str) -> KafkaTopicConfig:
        topic = next((item for item in self.topics if item.name == topic_name), None)
        if topic is None:
            raise ValueError(f"Topic config for {topic_name} not found.")

        return topic

    def get_all_configs(self, topic_name: str) -> dict[str, Any]:
        topic_config = self._get_topic_conf(topic_name).configs or {}
        return {**(self.configs or {}), **topic_config}
