import argparse
import csv
import json
from pathlib import Path

from transaction_risk_gate.models import Account, Transaction
from transaction_risk_gate.reporting import write_outputs
from transaction_risk_gate.risk_gate import RiskGate


def load_accounts(path: Path) -> dict[str, Account]:
    rows = json.loads(path.read_text(encoding="utf-8"))
    accounts = [Account.from_dict(row) for row in rows]
    return {account.account_id: account for account in accounts}


def load_transactions(path: Path) -> list[Transaction]:
    with path.open("r", newline="", encoding="utf-8") as f:
        return [Transaction.from_dict(row) for row in csv.DictReader(f)]


def evaluate_command(args: argparse.Namespace) -> int:
    accounts = load_accounts(Path(args.accounts))
    transactions = load_transactions(Path(args.transactions))
    gate = RiskGate(max_consecutive_incidents=args.max_consecutive_incidents)

    decisions = [
        gate.evaluate(transaction, accounts.get(transaction.account_id))
        for transaction in transactions
    ]
    summary = write_outputs(decisions, Path(args.output_dir))

    print("Transaction Risk Gate summary")
    print(json.dumps(summary, indent=2))
    print(f"Outputs written to: {args.output_dir}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Evaluate synthetic transactions against risk controls.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    evaluate = subparsers.add_parser("evaluate", help="Evaluate a CSV of transactions.")
    evaluate.add_argument("--transactions", required=True, help="Path to sample_transactions.csv")
    evaluate.add_argument("--accounts", required=True, help="Path to sample_accounts.json")
    evaluate.add_argument("--output-dir", default="outputs", help="Directory for CSV/JSON outputs")
    evaluate.add_argument("--max-consecutive-incidents", type=int, default=3)
    evaluate.set_defaults(func=evaluate_command)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())

