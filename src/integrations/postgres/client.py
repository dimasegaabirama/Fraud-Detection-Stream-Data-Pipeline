from logging import Logger

import psycopg2 as pg

from src.config.settings import AppSettings


class PostgresClient:
    _instance = None
    _connection = None

    logger: Logger | None = None

    def __new__(cls, logger: Logger, settings: AppSettings):

        if cls.logger is None:
            cls.logger = logger

        if cls._instance is None:
            cls.logger.info("Creating PostgresClient instance...")
            cls._instance = super().__new__(cls)

        if cls._connection is None:
            cls.logger.info("Establishing database connection for rules engine...")

            cls._connection = pg.connect(
                host="localhost",
                port=settings.rules.db.port,
                database=settings.rules.db.database,
                user=settings.rules.db.username,
                password=settings.rules.db.password.get_secret_value(),
            )

        return cls._instance

    @classmethod
    def set_connection(cls, connection: pg.extensions.connection):
        if cls._connection is not None:
            cls._connection.close()

        cls._connection = connection
        cls.logger.info("Database connection has been set.")

    @classmethod
    def get_connection(cls):
        if cls._connection is None:
            raise Exception("Database connection is not established.")
        return cls._connection

    @classmethod
    def close_connection(cls, cursor):
        if cursor is not None:
            cursor.close()
        if cls._connection is not None:
            cls._connection.commit()
            cls._connection.close()

        cls._connection = None
        cls._instance = None

        cls.logger.info("Database connection closed.")

    def execute_query(self, query: str, params: tuple = ()):
        cursor = self.get_connection().cursor()
        try:
            cursor.execute(query, params)
            result = cursor.fetchall()
            return result
        except Exception as e:
            self.logger.error(f"Error executing query: {e}")
            raise
        finally:
            self.close_connection(cursor)


if __name__ == "__main__":
    import logging

    from src.config.settings import AppSettings

    # Example usage
    logger = logging.getLogger(__name__)
    settings = AppSettings()

    db_client = PostgresClient(logger=logger, settings=settings)
    query = """
        select
            rc.rule_code,
            coalesce(tg.name, 'UNKNOWN')        as name,
            coalesce(rt.rule_type, 'UNKNOWN')   as rule_type,
            coalesce(ts.lookback_ms, 0)         as lookback_ms,
            case
                when ts.threshold_set_code is null then '{}'::jsonb
                else jsonb_build_object(
                    'low',    jsonb_build_object('value', ts.low_value,    'score', ts.low_score),
                    'medium', jsonb_build_object('value', ts.medium_value, 'score', ts.medium_score),
                    'high',   jsonb_build_object('value', ts.high_value,   'score', ts.high_score)
                )
            end                                 as threshold,
            coalesce(fs.factors, '[]'::jsonb)   as factors,
            rc.metric
        from rule_config rc
        left join factor_set      fs on fs.factor_code        = rc.factor_code
        left join threshold_set   ts on ts.threshold_set_code = rc.threshold_set_code
        left join threshold_group tg on tg.threshold_code     = ts.threshold_code
        left join rule_type       rt on rt.rule_type_code     = ts.rule_type_code
        where rc.is_active;
    """

    try:
        results = db_client.execute_query(query)
        for row in results:
            print(row)
    except Exception as e:
        logger.error(f"Failed to execute query: {e}")
