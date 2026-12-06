from __future__ import annotations

import ipaddress
import re
from collections.abc import Mapping
from datetime import datetime
from decimal import Decimal
from typing import Any

import pendulum
from pyflink.common import Row
from src.contracts.raw_events import Transaction

class StandarizeTransaction:
    """Standarize raw transaction maps/rows for downstream processing."""

    _lowercase_fields = {"segment", "transaction_type", "direction", "device_type", "status"}
    _uppercase_fields = {"currency"}
    _decimal_fields = {"amount"}
    _float_fields = {"latitude", "longitude"}
    _timestamp_fields = {"event_timestamp"}
    _ip_fields = {"ip_address"}

    @classmethod
    def set_fields(
        cls,
        lowercase_fields: set[str] | None = None,
        uppercase_fields: set[str] | None = None,
        decimal_fields: set[str] | None = None,
        float_fields: set[str] | None = None,
        timestamp_fields: set[str] | None = None,
        ip_fields: set[str] | None = None
    ):
        if lowercase_fields is not None:
            cls._lowercase_fields = lowercase_fields
        if uppercase_fields is not None:
            cls._uppercase_fields = uppercase_fields
        if decimal_fields is not None:
            cls._decimal_fields = decimal_fields
        if float_fields is not None:
            cls._float_fields = float_fields
        if timestamp_fields is not None:
            cls._timestamp_fields = timestamp_fields
        if ip_fields is not None:
            cls._ip_fields = ip_fields

    @staticmethod
    def _to_mapping(value: Any) -> dict[str, Any]:
        if isinstance(value, Row):
            if hasattr(value, "as_dict"):
                return value.as_dict()
            if hasattr(value, "_asdict"):
                return value._asdict()

        if isinstance(value, Mapping):
            return dict(value)

        if hasattr(value, "__dict__"):
            return {key: getattr(value, key) for key in vars(value) if not key.startswith("_")}

        if isinstance(value, (list, tuple)):
            return {str(index): item for index, item in enumerate(value)}

        raise TypeError(f"Unsupported event payload type: {type(value)!r}")

    @staticmethod
    def _parse_decimal(value: int | float | Decimal | str | None) -> Decimal | None:
        if value is None:
            return None
        if isinstance(value, Decimal):
            return value
        if isinstance(value, (int, float)):
            return Decimal(str(value))
        if isinstance(value, str):
            return Decimal(value.strip())
        raise TypeError(f"Unsupported decimal value: {type(value)!r}")

    @staticmethod
    def _parse_float(value: int | float | Decimal | str | None) -> float | None:
        if value is None:
            return None
        if isinstance(value, (int, float)):
            return float(value)
        if isinstance(value, Decimal):
            return float(value)
        if isinstance(value, str):
            return float(value.strip())
        raise TypeError(f"Unsupported float value: {type(value)!r}")

    @staticmethod
    def _parse_timestamp(value: datetime | str | None) -> datetime | None:
        if value is None:
            return None
        if isinstance(value, datetime):
            return value
        if isinstance(value, str):
            try:
                return pendulum.parse(value.strip())
            except (TypeError, ValueError):
                return pendulum.parse(value.strip(), strict=False)
        raise TypeError(f"Unsupported timestamp value: {type(value)!r}")

    @staticmethod
    def _parse_ip(value: str | None) -> str | None:
        if value is None:
            return None

        if isinstance(value, str):
            value = re.sub(
                pattern="\s",
                repl="",
                string=value
            )

            port_cleaned = re.sub(r":[0-9]{1,5}$", "", value)
            subnet_cleaned = re.sub(r"/[0-9]{1,2}$", "", port_cleaned)
            protocol_cleaned = re.sub(r"^https?://", "", subnet_cleaned)
            try:
                ip_address = ipaddress.ip_address(protocol_cleaned)
                return ip_address.compressed
            except ValueError:
                return None
        
        raise TypeError(f"Unsupported IP value: {type(value)!r}")

    @classmethod
    def map(cls, value: dict) -> dict[str, Any]:
        data = cls._to_mapping(value)
        normalized: dict[str, Any] = {}

        for key, raw in data.items():
            if raw is None:
                normalized[key] = None
                continue

            key_name = str(key)
            value_to_normalize = raw

            if isinstance(value_to_normalize, str):
                stripped = value_to_normalize.strip()

                if key_name in cls._uppercase_fields:
                    normalized[key_name] = stripped.upper()
                    continue
                if key_name in cls._lowercase_fields:
                    normalized[key_name] = stripped.lower()
                    continue
                if key_name in cls._decimal_fields:
                    normalized[key_name] = cls._parse_decimal(value_to_normalize)
                    continue
                if key_name in cls._float_fields:
                    normalized[key_name] = cls._parse_float(value_to_normalize)
                    continue
                if key_name in cls._timestamp_fields:
                    normalized[key_name] = cls._parse_timestamp(value_to_normalize)
                    continue
                if key_name in cls._ip_fields:
                    normalized[key_name] = cls._parse_ip(value_to_normalize)
                    continue

                normalized[key_name] = stripped
                continue

            if key_name in cls._decimal_fields:
                normalized[key_name] = cls._parse_decimal(value_to_normalize)
                continue
            if key_name in cls._float_fields:
                normalized[key_name] = cls._parse_float(value_to_normalize)
                continue
            if key_name in cls._timestamp_fields:
                normalized[key_name] = cls._parse_timestamp(value_to_normalize)
                continue

            normalized[key_name] = value_to_normalize

        return normalized

if __name__ == "__main__":
    transaction = Transaction(
        **{
            "event_id": "EVT-005",
            "transaction_id": "TRX-005",
            "user_id": "USR-001",
            "amount": 750000.00,
            "currency": "IDR",
            "segment": "RETAIL",
            "transaction_type": "TRANSFER",
            "direction": "OUT",
            "sender_account": "ACC-001",
            "receiver_account": "ACC-008",
            "ip_address": "103.25.10.21",
            "device_id": "DEV-001",
            "device_type": "MOBILE",
            "latitude": -6.2005,
            "longitude": 106.8169,
            "status": "SUCCESS",
            "event_timestamp": "2026-11-29T10:04:00+07:00"
        }
    )

    cleaned_transaction = StandarizeTransaction.map(transaction)
