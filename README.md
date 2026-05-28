# Transaction Risk Gate

Public portfolio demo for risk operations, fraud analysis, application support, and technical support roles.

This project simulates a transaction risk gate. It evaluates synthetic account transactions against operational controls, returns clear approval or rejection decisions, writes audit-friendly outputs, and exposes a small optional API for integration testing.

No real customer data, production logs, credentials, personal paths, or proprietary business logic are included.

## What This Demonstrates

- Risk monitoring and operational controls
- Transaction approval/rejection workflows
- Structured reason codes for incident triage
- Data validation and defensive input handling
- Python automation with CLI and API entry points
- Dashboard-ready CSV and JSON reporting
- Technical documentation for support and operations teams

## Quickstart

```powershell
cd transaction-risk-gate
python -m transaction_risk_gate.cli evaluate --transactions data/sample_transactions.csv --accounts data/sample_accounts.json
```

The command writes:

```text
outputs/decisions_log.csv
outputs/decisions_latest.json
outputs/summary_report.json
```

## Optional API

Install dependencies:

```powershell
pip install -r requirements.txt
```

Run the API:

```powershell
python -m uvicorn transaction_risk_gate.api:app --reload
```

Health check:

```powershell
curl http://localhost:8000/health
```

Evaluate a transaction:

```powershell
curl -X POST http://localhost:8000/evaluate `
  -H "Content-Type: application/json" `
  -d "{\"transaction\":{\"transaction_id\":\"txn_api_001\",\"account_id\":\"acct_1001\",\"amount\":125.50,\"category\":\"retail\"},\"account\":{\"account_id\":\"acct_1001\",\"daily_limit\":1000,\"daily_total\":250,\"max_transaction_amount\":500,\"consecutive_incidents\":0}}"
```

## Reason Codes

- `APPROVED`: Transaction passed all controls.
- `MISSING_REQUIRED_FIELD`: Required transaction or account data is missing.
- `INVALID_AMOUNT`: Amount is zero, negative, or not numeric.
- `DAILY_LIMIT_EXCEEDED`: Account daily spend plus transaction amount exceeds the configured daily limit.
- `MAX_EXPOSURE_EXCEEDED`: Transaction amount exceeds the account's maximum single-transaction exposure.
- `CONSECUTIVE_INCIDENT_PAUSE`: Account is temporarily blocked because recent incidents exceeded the allowed threshold.

## Example Decision

```json
{
  "transaction_id": "txn_0002",
  "account_id": "acct_1001",
  "decision": "REJECTED",
  "reason_code": "MAX_EXPOSURE_EXCEEDED",
  "amount": 650.0
}
```

## Security And Privacy

This is a sanitized portfolio project. It uses generic transactions, accounts, risk limits, approvals, rejections, and incidents. All input data is synthetic and safe to publish.

## Recruiter Summary

In under five minutes, this demo shows a working operational risk control flow: validate incoming transaction data, apply configurable limits, approve or reject requests, generate reason codes, and produce audit-ready reporting for support and incident review.
