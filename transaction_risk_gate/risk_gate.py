from transaction_risk_gate.models import (
    Account,
    Decision,
    ReasonCode,
    RiskDecision,
    Transaction,
)


class RiskGate:
    def __init__(self, max_consecutive_incidents: int = 3) -> None:
        self.max_consecutive_incidents = max_consecutive_incidents

    def evaluate(self, transaction: Transaction, account: Account | None) -> RiskDecision:
        missing_fields = [
            not transaction.transaction_id,
            not transaction.account_id,
            account is None,
        ]
        if any(missing_fields):
            return self._reject(transaction, account, ReasonCode.MISSING_REQUIRED_FIELD)

        if transaction.amount is None or transaction.amount <= 0:
            return self._reject(transaction, account, ReasonCode.INVALID_AMOUNT)

        if account.consecutive_incidents >= self.max_consecutive_incidents:
            return self._reject(transaction, account, ReasonCode.CONSECUTIVE_INCIDENT_PAUSE)

        if transaction.amount > account.max_transaction_amount:
            return self._reject(transaction, account, ReasonCode.MAX_EXPOSURE_EXCEEDED)

        daily_total_after = account.daily_total + transaction.amount
        if daily_total_after > account.daily_limit:
            return self._reject(transaction, account, ReasonCode.DAILY_LIMIT_EXCEEDED)

        return RiskDecision(
            transaction_id=transaction.transaction_id,
            account_id=transaction.account_id,
            decision=Decision.APPROVED,
            reason_code=ReasonCode.APPROVED,
            amount=transaction.amount,
            category=transaction.category,
            daily_total_before=account.daily_total,
            daily_total_after=daily_total_after,
            daily_limit=account.daily_limit,
            max_transaction_amount=account.max_transaction_amount,
            consecutive_incidents=account.consecutive_incidents,
        )

    def _reject(
        self,
        transaction: Transaction,
        account: Account | None,
        reason_code: ReasonCode,
    ) -> RiskDecision:
        daily_total = account.daily_total if account else None
        amount = transaction.amount
        daily_total_after = daily_total
        if daily_total is not None and amount is not None and amount > 0:
            daily_total_after = daily_total + amount

        return RiskDecision(
            transaction_id=transaction.transaction_id,
            account_id=transaction.account_id,
            decision=Decision.REJECTED,
            reason_code=reason_code,
            amount=amount,
            category=transaction.category,
            daily_total_before=daily_total,
            daily_total_after=daily_total_after,
            daily_limit=account.daily_limit if account else None,
            max_transaction_amount=account.max_transaction_amount if account else None,
            consecutive_incidents=account.consecutive_incidents if account else None,
        )

