from datetime import datetime
from logging import Logger

from pydantic import ValidationError
from pyflink.common import Time, Types
from pyflink.datastream.functions import KeyedProcessFunction, RuntimeContext
from pyflink.datastream.state import StateTtlConfig, ValueStateDescriptor

from integrations.redis.reader.blacklist_reader import BlacklistReader
from src.application.transform.helpers import StandarizeTransaction
from src.common.tags import BLACKLIST_TAG, DEAD_LETTER_TAG, DUPLICATE_TAG
from src.config.settings import AppSettings
from src.contracts.cleaned_events import CleanedTransaction
from src.contracts.raw_events import Transaction
from src.contracts.side_events import BlacklistEvent, DeadLetterEvent, DuplicateEvent
from src.models.enums import BlacklistType


class TransformTransaction(KeyedProcessFunction):
    def __init__(self, logger: Logger, settings: AppSettings, blacklist_reader: BlacklistReader):
        self.logger = logger
        self.blacklist_reader = blacklist_reader
        self.settings = settings.job

    def open(self, runtime_context: RuntimeContext):
        ttl_config = StateTtlConfig(
            update_type=StateTtlConfig.UpdateType.OnCreateAndWrite,
            state_visibility=StateTtlConfig.StateVisibility.NeverReturnExpired,
            ttl=Time.milliseconds(self.settings.state.dedup_ttl_ms),
            cleanup_strategies=StateTtlConfig.CleanupStrategies.RocksdbCompactFilterCleanupStrategy(
                1000
            ),
        )

        self.seen = runtime_context.get_state(
            ValueStateDescriptor("seen", Types.BOOLEAN()).enable_time_to_live(ttl_config=ttl_config)
        )

    def _is_transaction_blocked(
        self, value: dict, user_id_field: str | None = None, ip_address_field: str | None = None
    ):
        user_id = value.get(user_id_field)
        ip_address = value.get(ip_address_field)

        if user_id and self.blacklist_reader.is_blacklisted(user_id, BlacklistType.USER_ID):
            return BlacklistType.USER_ID

        if ip_address and self.blacklist_reader.is_blacklisted(
            ip_address, BlacklistType.IP_ADDRESS
        ):
            return BlacklistType.IP_ADDRESS

        return None

    def _get_processed_timestamp_ms(self, ctx: "KeyedProcessFunction.Context") -> int:
        return ctx.timer_service().current_processing_time()

    def _get_event_timestamp_ms(self, date: datetime) -> int:
        return date.timestamp() * 1000

    def process_element(self, value, ctx: "KeyedProcessFunction.Context"):

        try:
            transaction = Transaction.model_validate(value).model_dump()
            standarize_transaction = StandarizeTransaction.map(transaction)

            is_blocked = self._is_transaction_blocked(
                value=standarize_transaction, user_id_field="user_id", ip_address_field="ip_address"
            )

            if is_blocked:
                self.logger.debug(f"Blacklist: transaction_id={ctx.get_current_key()}")
                yield (
                    BLACKLIST_TAG,
                    BlacklistEvent(reason=is_blocked, value=standarize_transaction).to_row(),
                )
                return

            if self.seen.value():
                self.logger.debug(f"Duplicate: transaction_id={ctx.get_current_key()}")
                yield DUPLICATE_TAG, DuplicateEvent(value=standarize_transaction).to_row()
                return

            self.seen.update(True)

            yield CleanedTransaction(
                **standarize_transaction,
                event_timestamp_ms=self._get_event_timestamp_ms(
                    standarize_transaction["event_timestamp"]
                ),
                processed_timestamp_ms=self._get_processed_timestamp_ms(ctx),
            ).to_row()

        except ValidationError as exc:
            self.logger.debug(f"Invalid: transaction_id={ctx.get_current_key()}")
            yield DEAD_LETTER_TAG, DeadLetterEvent(info=f"ERROR: {exc}", value=value).to_row()
