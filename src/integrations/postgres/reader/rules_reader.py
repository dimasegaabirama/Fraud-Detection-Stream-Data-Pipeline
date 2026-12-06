from logging import Logger

from src.config.settings import AppSettings
from src.integrations.postgres import PostgresClient
from src.contracts.rule_events import RuleEvent

class PostgresReader:

    QUERY = """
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
            rc.metric,
            rc.version,
            rc.is_active
        from rule_config rc
        left join factor_set      fs on fs.factor_code        = rc.factor_code
        left join threshold_set   ts on ts.threshold_set_code = rc.threshold_set_code
        left join threshold_group tg on tg.threshold_code     = ts.threshold_code
        left join rule_type       rt on rt.rule_type_code     = ts.rule_type_code
        """

    def __init__(
        self, logger: Logger, settings: AppSettings, postgres_client: PostgresClient | None = None
    ):
        self.logger = logger
        self.settings = settings.rules

        self.postgres_client = PostgresClient(logger=logger, settings=settings) if postgres_client is None else postgres_client
        self.connection = self.postgres_client.get_connection()


    def get_rules(self):
        if self.settings.version_override:
            self.logger.info("Fetching rules with version override...")
            
            rules: list[RuleEvent] = []
            version_override = self.settings.version_override

            for rule, version in version_override.items():
                query_with_version = f"{self.QUERY} where name = '{rule}' and version = '{version}'"
                
                rows = self.postgres_client.execute_query(query_with_version)
                self.logger.debug(f"Executing query: {query_with_version}")
                
                fields = list(RuleEvent.model_fields.keys())
                result = [RuleEvent(**dict(zip(fields, row))) for row in rows]
                
                rules.extend(result)

            return rules
        else:
            self.logger.info("No version override provided, fetching rules without version override...")

            query = f"{self.QUERY} where rc.is_active = true"
            self.logger.debug(f"Executing query: {query}")

            rows = self.postgres_client.execute_query(query)

            fields = list(RuleEvent.model_fields.keys())
            result = [RuleEvent(**dict(zip(fields, row))) for row in rows]

            return result

if __name__ == "__main__":
    import logging 
    
    logger = logging.getLogger(__name__)
    settings = AppSettings()

    reader = PostgresReader(logger=logger, settings=AppSettings())
    print(reader.get_rules())
