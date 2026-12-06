from logging import Logger
from functools import partial
from contextlib import contextmanager

import pendulum

from pyflink.common import Types
from pyflink.datastream.functions import KeyedProcessFunction, RuntimeContext
from pyflink.datastream.state import ValueStateDescriptor, MapStateDescriptor, MapState

from src.config.settings import AppSettings
from src.contracts.cleaned_events import CleanedTransaction


class BucketEngine(KeyedProcessFunction):

    def __init__(self, logger: Logger, settings: AppSettings):
        super().__init__()
        self.logger = logger
        self.settings = settings
        
        self.bucket_ms = self.settings.job.state.bucket_ms
        self.max_lookback_ms = self.settings.job.state.max_lookback_ms

    def _add_event_to_bucket(
        self, 
        bucket_id: int, 
        value: CleanedTransaction
    ) -> None:
        items = self.bucket_lookup.get(bucket_id) or []
        items.append(value)
        self.bucket_lookup.put(bucket_id, items)

    def _update_bucket_range(
        self, 
        bucket_id: int, 
        value: CleanedTransaction, 
    ) -> None:
        event_timestamp = value.event_timestamp_ms
        
        last_ts = max(event_timestamp, self.last_ts.value() or 0)
        self.last_ts.update(last_ts)

        oldest_ts = self.oldest_ts.value()
        oldest_ts = bucket_id if oldest_ts is None or bucket_id < oldest_ts else oldest_ts

        cutoff_bucket = (last_ts - self.max_lookback_ms) // self.bucket_ms
        
        while oldest_ts < cutoff_bucket:
            self.bucket_lookup.remove(oldest_ts)
            oldest_ts += 1
        
        self.oldest_ts.update(oldest_ts)

    def open(self, runtime_context: RuntimeContext):
        self.bucket_lookup = runtime_context.get_map_state(
            MapStateDescriptor(
                name = "bucket_lookup",
                key_type = Types.INT(),
                value_type = Types.LIST(
                    Types.ROW(
                        *CleanedTransaction.row_type_info().get_field_types()
                    )
                )
            )
        )
        self.oldest_ts = runtime_context.get_state(
            ValueStateDescriptor("oldest_ts", Types.INT())
        )

        self.last_ts = runtime_context.get_state(
            ValueStateDescriptor("last_ts", Types.INT())
        )

    def process_element(self, value, ctx: "KeyedProcessFunction.Context"):
        cleaned_event = CleanedTransaction.model_validate(value)
        
        bucket_id = cleaned_event.event_timestamp_ms // self.bucket_ms

        self._add_event_to_bucket(
            bucket_id=bucket_id,
            value=cleaned_event
        )

        self._update_bucket_range(
            bucket_id=bucket_id,
            value=cleaned_event
        )

