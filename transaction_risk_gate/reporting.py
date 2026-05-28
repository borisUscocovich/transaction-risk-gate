import csv
import json
from collections import Counter
from pathlib import Path
from typing import Iterable

from transaction_risk_gate.models import RiskDecision


def write_outputs(decisions: Iterable[RiskDecision], output_dir: Path) -> dict:
    output_dir.mkdir(parents=True, exist_ok=True)
    decision_rows = [decision.to_dict() for decision in decisions]

    log_path = output_dir / "decisions_log.csv"
    latest_path = output_dir / "decisions_latest.json"
    summary_path = output_dir / "summary_report.json"

    if decision_rows:
        with log_path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(decision_rows[0].keys()))
            writer.writeheader()
            writer.writerows(decision_rows)
    else:
        log_path.write_text("", encoding="utf-8")

    latest_path.write_text(json.dumps(decision_rows, indent=2), encoding="utf-8")

    total = len(decision_rows)
    approved = sum(1 for row in decision_rows if row["decision"] == "APPROVED")
    rejected = total - approved
    reasons = Counter(row["reason_code"] for row in decision_rows)

    summary = {
        "total_processed": total,
        "approved": approved,
        "rejected": rejected,
        "approval_rate": round(approved / total, 4) if total else 0.0,
        "rejection_rate": round(rejected / total, 4) if total else 0.0,
        "reason_code_counts": dict(sorted(reasons.items())),
    }
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary

