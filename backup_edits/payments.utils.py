"""Backup of payments/utils.py

Contains the current implementation of `normalize_amount_to_cents` before
restoring repository files to their previous state.
"""
from typing import Any


def normalize_amount_to_cents(value: Any) -> int:
    if value is None:
        raise ValueError("No amount provided")

    if isinstance(value, int) and not isinstance(value, bool):
        if value <= 0:
            raise ValueError("amount must be > 0")
        return value if value >= 100 else value * 100

    if isinstance(value, float):
        cents = int(round(value * 100))
        if cents <= 0:
            raise ValueError("amount must be > 0")
        return cents

    if isinstance(value, str):
        s = value.strip()
        if s == "":
            raise ValueError("empty amount string")
        try:
            if "." in s:
                f = float(s)
                cents = int(round(f * 100))
                if cents <= 0:
                    raise ValueError("amount must be > 0")
                return cents
            i = int(s)
            if i <= 0:
                raise ValueError("amount must be > 0")
            return i if i >= 100 else i * 100
        except ValueError:
            raise ValueError(f"Unable to parse amount: {value!r}")

    raise ValueError(f"Unsupported amount type: {type(value).__name__}")
