import unittest

from transaction_risk_gate.models import Account, ReasonCode, Transaction
from transaction_risk_gate.risk_gate import RiskGate


class RiskGateTests(unittest.TestCase):
    def setUp(self) -> None:
        self.gate = RiskGate(max_consecutive_incidents=3)
        self.account = Account(
            account_id="acct_test",
            daily_limit=1000.0,
            daily_total=100.0,
            max_transaction_amount=500.0,
            consecutive_incidents=0,
        )

    def test_approved_transaction(self) -> None:
        tx = Transaction("txn_ok", "acct_test", 100.0, "retail")
        decision = self.gate.evaluate(tx, self.account)
        self.assertEqual(decision.reason_code, ReasonCode.APPROVED)
        self.assertEqual(decision.decision.value, "APPROVED")

    def test_missing_required_field(self) -> None:
        tx = Transaction("txn_missing", "", 100.0, "retail")
        decision = self.gate.evaluate(tx, None)
        self.assertEqual(decision.reason_code, ReasonCode.MISSING_REQUIRED_FIELD)

    def test_invalid_amount(self) -> None:
        tx = Transaction("txn_bad_amount", "acct_test", -1.0, "retail")
        decision = self.gate.evaluate(tx, self.account)
        self.assertEqual(decision.reason_code, ReasonCode.INVALID_AMOUNT)

    def test_daily_limit_exceeded(self) -> None:
        self.account.max_transaction_amount = 1000.0
        tx = Transaction("txn_daily", "acct_test", 950.0, "travel")
        decision = self.gate.evaluate(tx, self.account)
        self.assertEqual(decision.reason_code, ReasonCode.DAILY_LIMIT_EXCEEDED)

    def test_max_exposure_exceeded(self) -> None:
        tx = Transaction("txn_exposure", "acct_test", 600.0, "electronics")
        decision = self.gate.evaluate(tx, self.account)
        self.assertEqual(decision.reason_code, ReasonCode.MAX_EXPOSURE_EXCEEDED)

    def test_consecutive_incident_pause(self) -> None:
        account = Account("acct_paused", 1000.0, 0.0, 500.0, consecutive_incidents=3)
        tx = Transaction("txn_paused", "acct_paused", 100.0, "retail")
        decision = self.gate.evaluate(tx, account)
        self.assertEqual(decision.reason_code, ReasonCode.CONSECUTIVE_INCIDENT_PAUSE)


if __name__ == "__main__":
    unittest.main()
