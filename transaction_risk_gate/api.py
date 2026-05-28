from typing import Any

from fastapi import FastAPI, HTTPException

from transaction_risk_gate.models import Account, Transaction
from transaction_risk_gate.risk_gate import RiskGate


app = FastAPI(title="Transaction Risk Gate")
gate = RiskGate()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/evaluate")
def evaluate(payload: dict[str, Any]) -> dict[str, Any]:
    try:
        transaction = Transaction.from_dict(payload.get("transaction", {}))
        account_payload = payload.get("account")
        account = Account.from_dict(account_payload) if account_payload else None
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Invalid payload: {exc}") from exc

    return gate.evaluate(transaction, account).to_dict()

