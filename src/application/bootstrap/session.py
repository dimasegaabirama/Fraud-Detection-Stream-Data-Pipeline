from logging import Logger

from pyflink.common.configuration import Configuration
from pyflink.datastream import StreamExecutionEnvironment

from src.config.settings import AppSettings


class FraudDetectionEnvirontment:

    _instance = None
    _env: StreamExecutionEnvironment | None = None
    _config: Configuration | None = None

    def __new__(cls, logger: Logger, settings: AppSettings):
        
        logger.info("Creating stream environment...")

        if cls._instance is None:
            cls._instance = super().__new__(cls)

        if cls._env is None:
            logger.info("Stream environment doesn`t exists, create new stream environtment!")
            
            if cls._config is None:
                flink_config = settings.job.to_flink_config()
                
                cls._config = Configuration()
                for key, conf in flink_config.items():
                    cls._config.set_string(key, conf)
                                
            cls._env = StreamExecutionEnvironment.get_execution_environment(cls._config)
        else:
            logger.info("Stream environtment exists...")

        return cls._instance

    def __init__(self, logger: Logger, settings: AppSettings):
        self.logger = logger
        self.settings = settings

    @classmethod
    def set_config(cls, configs: dict[str, str]):
        if cls._env is None or cls._config is None:
            raise RuntimeError(
                "Stream environment must be initialized before setting configuration."
            )
        
        for key, conf in configs.items():
            cls._config.set_string(key, conf)
        
        cls._env.configure(cls._config)


if __name__ == "__main__":
    pass
    