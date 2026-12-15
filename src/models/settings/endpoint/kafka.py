from .base import BASE_CONFIG, BaseEndpointConfig
from typing import Literal, Any
from pydantic import BaseModel


class KafkaTopicConfig(BaseModel):
    name: str
    startup_mode: Literal["earliest-offset", "latest-offset", "group-offsets", "timestamp", "specific-offsets"] = "group-offsets"
    configs: dict[str, Any]

class KafkaConfig(BaseEndpointConfig):
    type: Literal["kafka"] 
    topics: list[KafkaTopicConfig]

    def _get_topic_conf(self, topic_name) -> KafkaTopicConfig:
        topic = [topic_config for topic_config in self.topics if topic_config.name == topic_name]
        if not topic:
            raise ValueError(f"Topic config for {topic_name} not found !!")
        
        return topic[0]

    def get_all_configs(self, topic_name):
        topic_config = self._get_topic_conf(topic_name).configs or {}
        return {**self.configs, **topic_config}