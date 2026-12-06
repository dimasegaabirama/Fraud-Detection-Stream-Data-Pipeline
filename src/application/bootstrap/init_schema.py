from logging import Logger

from pyflink.datastream import StreamExecutionEnvironment
from pyflink.table import StreamTableEnvironment

from src.common.names import SINK_HIVE_NAME, SINK_KAFKA_NAME, SOURCE_NAME
from src.config.settings import AppSettings
from src.models.endpoint import Endpoint, HiveEndpoint, KafkaEndpoint
from src.utils.hive_utils import HiveUtils

DEFAULT_CATALOG = "default_catalog"
DEFAULT_DATABASE = "default_database"


def _sql_str(value: object) -> str:
    """Escape a value for use inside a single-quoted Flink SQL string literal."""
    return str(value).replace("'", "''")


class BootstrapInitializer:
    def __init__(
        self,
        logger: Logger,
        settings: AppSettings,
        env: StreamExecutionEnvironment,
    ):
        self.logger = logger
        self.settings = settings

        self.env = env
        self.t_env = StreamTableEnvironment.create(env)

    # Helpers

    @staticmethod
    def _extract_endpoint(sources_or_sinks: list[Endpoint], name: str) -> Endpoint:
        config = next((value for value in sources_or_sinks if value.name == name), None)
        if config is None:
            raise ValueError(f"Configuration not found: {name}")
        return config

    @staticmethod
    def _kafka_jaas_config(config: KafkaEndpoint) -> str:
        return (
            "org.apache.flink.kafka.shaded.org.apache.kafka.common.security.plain."
            f'PlainLoginModule required username="{config.username}" '
            f'password="{config.password}";'
        )

    def _kafka_common_options(self, config: KafkaEndpoint) -> str:
        return f"""
            'connector' = 'kafka',
            'topic' = '{_sql_str(config.topic)}',
            'properties.bootstrap.servers' = '{_sql_str(config.bootstrap_servers)}',
            'properties.security.protocol' = 'SASL_PLAINTEXT',
            'properties.sasl.mechanism' = 'PLAIN',
            'properties.sasl.jaas.config' = '{_sql_str(self._kafka_jaas_config(config))}',
        """

    def _restore_default_catalog(self) -> None:
        self.t_env.use_catalog(DEFAULT_CATALOG)
        self.t_env.use_database(DEFAULT_DATABASE)


    # CDC (Postgres rules)
    
    def create_cdc_rules(self) -> None:
        config = self.settings.rules.db
        base_cdc_config = f"""
            'connector' = 'postgres-cdc',
            'hostname' = '{_sql_str(config.hostname)}',
            'port' = '{_sql_str(config.port)}',
            'username' = '{_sql_str(config.username)}',
            'password' = '{_sql_str(config.password.get_secret_value())}',
            'database-name' = '{_sql_str(config.database)}',
            'schema-name' = '{_sql_str(config.db_schema)}',
            'decoding.plugin.name' = 'pgoutput',
        """

        tables = [
            (
                "threshold_group_cdc",
                """
                threshold_code STRING,
                name           STRING,
                description    STRING,
                PRIMARY KEY (threshold_code) NOT ENFORCED
                """,
                "threshold_group",
                "flink_threshold_group",
            ),
            (
                "rule_type_cdc",
                """
                rule_type_code STRING,
                rule_type      STRING,
                description    STRING,
                PRIMARY KEY (rule_type_code) NOT ENFORCED
                """,
                "rule_type",
                "flink_rule_type",
            ),
            (
                "threshold_set_cdc",
                """
                threshold_code STRING,
                rule_type_code STRING,
                lookback_ms    BIGINT,
                low_value      DECIMAL(38, 6),
                low_score      SMALLINT,
                medium_value   DECIMAL(38, 6),
                medium_score   SMALLINT,
                high_value     DECIMAL(38, 6),
                high_score     SMALLINT,
                threshold_set_code AS threshold_code || '-' || rule_type_code,
                PRIMARY KEY (threshold_code, rule_type_code) NOT ENFORCED
                """,
                "threshold_set",
                "flink_threshold_set",
            ),
            (
                "factor_set_cdc",
                """
                factor_code    STRING,
                threshold_code STRING,
                factors        STRING,
                PRIMARY KEY (factor_code) NOT ENFORCED
                """,
                "factor_set",
                "flink_factor_set",
            ),
            (
                "rule_config_cdc",
                """
                rule_code          STRING,
                name               STRING,
                threshold_set_code STRING,
                factor_code        STRING,
                metric             STRING,
                score_group        STRING,
                is_active          BOOLEAN,
                version            INT,
                updated_by         STRING,
                updated_at         TIMESTAMP_LTZ(6),
                PRIMARY KEY (rule_code) NOT ENFORCED
                """,
                "rule_config",
                "flink_rule_config",
            ),
            (
                "action_set_cdc",
                """
                action_code STRING,
                action_name STRING,
                min_score   INT,
                severity    INT,
                description STRING,
                PRIMARY KEY (action_code) NOT ENFORCED
                """,
                "action_set",
                "flink_action_set",
            ),
        ]

        self.logger.info("Initialize CDC Postgres...")
        for flink_name, columns, pg_table, slot in tables:
            ddl = f"""
                CREATE TEMPORARY TABLE IF NOT EXISTS {flink_name} (
                    {columns}
                ) WITH (
                    {base_cdc_config}
                    'table-name' = '{pg_table}',
                    'slot.name' = '{slot}'
                )
            """
            try:
                self.t_env.execute_sql(ddl)
                self.logger.info("CDC table created: %s", flink_name)
            except Exception as error:
                # Do not log the DDL: it contains the DB password.
                self.logger.error("Failed to create CDC table %s: %s", flink_name, error)
                raise

    # ------------------------------------------------------------------ #
    # Kafka source
    # ------------------------------------------------------------------ #
    def create_source_transactions(self, source_name: str) -> None:
        config = self._extract_endpoint(self.settings.pipeline.sources, source_name)
        if not isinstance(config, KafkaEndpoint):
            raise ValueError(f"Kafka source configuration expected: {source_name}")

        # NOT NULL removed on purpose: with 'json.fail-on-missing-field' = 'false'
        # a missing field becomes NULL and would violate NOT NULL at runtime.
        # Validate required fields downstream instead.
        #
        # TO_TIMESTAMP expects 'yyyy-MM-dd HH:mm:ss[.fff]'. If event_timestamp is
        # ISO-8601 (with 'T' / 'Z'), adjust the expression to match your data.
        ddl = f"""
            CREATE TEMPORARY TABLE IF NOT EXISTS {source_name} (
                event_id          STRING,
                transaction_id    STRING,
                user_id           STRING,
                amount            DECIMAL(18, 2),
                currency          STRING,
                segment           STRING,
                transaction_type  STRING,
                direction         STRING,
                sender_account    STRING,
                receiver_account  STRING,
                merchant_id       STRING,
                ip_address        STRING,
                device_id         STRING,
                device_type       STRING,
                latitude          DOUBLE,
                longitude         DOUBLE,
                status            STRING,
                event_timestamp   STRING,
                event_time AS TO_TIMESTAMP(event_timestamp),
                WATERMARK FOR event_time AS event_time - INTERVAL '5' SECOND
            ) WITH (
                {self._kafka_common_options(config)}
                'scan.startup.mode' = 'latest-offset',
                'format' = 'json',
                'json.fail-on-missing-field' = 'false',
                'json.ignore-parse-errors' = 'true'
            )
        """

        try:
            self.logger.info("Initialize Kafka source: %s", source_name)
            self.t_env.execute_sql(ddl)
        except Exception as error:
            self.logger.error("Failed to create Kafka source %s: %s", source_name, error)
            raise ValueError(f"Failed to create Kafka source: {source_name}") from error

    # ------------------------------------------------------------------ #
    # Kafka sink
    # ------------------------------------------------------------------ #
    def create_sink_kafka(self, sink_name: str) -> None:
        config = self._extract_endpoint(self.settings.pipeline.sinks, sink_name)
        if not isinstance(config, KafkaEndpoint):
            raise ValueError(f"Kafka sink configuration expected: {sink_name}")

        ddl = f"""
            CREATE TEMPORARY TABLE IF NOT EXISTS {sink_name} (
                alert_id        STRING,
                transaction_id  STRING,
                user_id         STRING,
                fraud_type      STRING,
                final_score     INT,
                observed_value  DECIMAL(20, 4),
                threshold_value DECIMAL(20, 4),
                event_time      TIMESTAMP(3),
                detected_at     TIMESTAMP(3)
            ) WITH (
                {self._kafka_common_options(config)}
                'format' = 'json'
            )
        """

        try:
            self.logger.info("Initialize Kafka sink: %s", sink_name)
            self.t_env.execute_sql(ddl)
        except Exception as error:
            self.logger.error("Failed to create Kafka sink %s: %s", sink_name, error)
            raise ValueError(f"Failed to create Kafka sink: {sink_name}") from error

    # ------------------------------------------------------------------ #
    # Hive sink
    # ------------------------------------------------------------------ #
    def create_sink_hive(self, sink_name: str) -> None:
        config = self._extract_endpoint(self.settings.pipeline.sinks, sink_name)
        if not isinstance(config, HiveEndpoint):
            raise ValueError(f"Hive sink configuration expected: {sink_name}")

        table_path = f"{config.catalog}.{config.database}.{config.table}"

        # Partition columns (year, month, day) must NOT be repeated in the column
        # list. When inserting, put them last in the SELECT in the same order.
        # No trailing ';' - it can cause parse errors with the Hive dialect.
        ddl = f"""
            CREATE TABLE IF NOT EXISTS {table_path} (
                alert_id        STRING,
                transaction_id  STRING,
                user_id         STRING,
                fraud_type      STRING,
                tier            STRING,
                observed_value  DECIMAL(20, 4),
                threshold_value DECIMAL(20, 4),
                base_score      DOUBLE,
                factor          DOUBLE,
                final_score     INT,
                evidence        MAP<STRING, STRING>,
                group_key       STRING,
                event_time      TIMESTAMP,
                detected_at     TIMESTAMP
            )
            PARTITIONED BY (`year` STRING, `month` STRING, `day` STRING)
            STORED AS PARQUET
            TBLPROPERTIES (
                'parquet.compression' = 'SNAPPY',
                'partition.time-extractor.timestamp-pattern' =
                    '$year-$month-$day 00:00:00',
                'sink.partition-commit.trigger' = 'partition-time',
                'sink.partition-commit.delay' = '1 d',
                'sink.partition-commit.policy.kind' = 'metastore,success-file',
                'auto-compaction' = 'true',
                'compaction.small-files.avg-size' = '15MB',
                'compaction.file-size' = '128MB'
            )
        """

        try:
            self.logger.info("Create Hive table: %s", table_path)
            with HiveUtils.use_hive_dialect(self.t_env) as hive_dialect:
                catalog = hive_dialect.create_or_replace_catalog(
                    t_env=self.t_env,
                    catalog_name=config.catalog,
                    hive_conf_dir=config.hive_conf_dir,
                    hadoop_conf_dir=config.hadoop_conf_dir,
                )
                hive_dialect.create_or_replace_database(
                    t_env=self.t_env,
                    database_name=config.database,
                    catalog=catalog,
                )
                self.t_env.execute_sql(ddl)
        except Exception as error:
            self.logger.error("Failed to create Hive sink table %s: %s", table_path, error)
            raise ValueError(f"Failed to create Hive sink table: {table_path}") from error
        finally:
            # Hive catalog may have become the active one; switch back so later
            # statements do not land in the Hive Metastore.
            self._restore_default_catalog()

    # ------------------------------------------------------------------ #
    # Entry point
    # ------------------------------------------------------------------ #
    def initialize(self) -> None:
        self.create_cdc_rules()
        self.create_source_transactions(SOURCE_NAME)
        self.create_sink_kafka(SINK_KAFKA_NAME)
        self.create_sink_hive(SINK_HIVE_NAME)