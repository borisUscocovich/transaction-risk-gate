from dataclasses import dataclass
from enum import Enum
from typing import Any


class ReasonCode(str, Enum):
    APPROVED = "APPROVED"
    MISSING_REQUIRED_FIELD = "MISSING_REQUIRED_FIELD"
    INVALID_AMOUNT = "INVALID_AMOUNT"
    DAILY_LIMIT_EXCEEDED = "DAILY_LIMIT_EXCEEDED"
    MAX_EXPOSURE_EXCEEDED = "MAX_EXPOSURE_EXCEEDED"
    CONSECUTIVE_INCIDENT_PAUSE = "CONSECUTIVE_INCIDENT_PAUSE"


class Decision(str, Enum):
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"


@dataclass
class Account:
    account_id: str
    daily_limit: float
    daily_total: float
    max_transaction_amount: float
    consecutive_incidents: int = 0

    @classmethod
    def from_dict(cls, row: dict[str, Any]) -> "Account":
        return cls(
            account_id=str(row.get("account_id", "")).strip(),
            daily_limit=float(row.get("daily_limit", 0) or 0),
            daily_total=float(row.get("daily_total", 0) or 0),
            max_transaction_amount=float(row.get("max_transaction_amount", 0) or 0),
            consecutive_incidents=int(row.get("consecutive_incidents", 0) or 0),
        )


@dataclass
class Transaction:
    transaction_id: str
    account_id: str
    amount: float | None
    category: str = "general"

    @classmethod
    def from_dict(cls, row: dict[str, Any]) -> "Transaction":
        raw_amount = row.get("amount")
        try:
            amount = float(raw_amount)
        except (TypeError, ValueError):
            amount = None

        return cls(
            transaction_id=str(row.get("transaction_id", "")).strip(),
            account_id=str(row.get("account_id", "")).strip(),
            amount=amount,
            category=str(row.get("category", "general")).strip() or "general",
        )


@dataclass
class RiskDecision:
    transaction_id: str
    account_id: str
    decision: Decision
    reason_code: ReasonCode
    amount: float | None
    category: str
    daily_total_before: float | None = None
    daily_total_after: float | None = None
    daily_limit: float | None = None
    max_transaction_amount: float | None = None
    consecutive_incidents: int | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "transaction_id": self.transaction_id,
            "account_id": self.account_id,
            "decision": self.decision.value,
            "reason_code": self.reason_code.value,
            "amount": self.amount,
            "category": self.category,
            "daily_total_before": self.daily_total_before,
            "daily_total_after": self.daily_total_after,
            "daily_limit": self.daily_limit,
            "max_transaction_amount": self.max_transaction_amount,
            "consecutive_incidents": self.consecutive_incidents,
        }

