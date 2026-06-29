import argparse
import json
import re
from datetime import datetime, timezone, timedelta
from pathlib import Path


PLAN_ID_PATTERN = re.compile(r"^[A-Z][A-Za-z0-9]*$")


def main():
    parser = argparse.ArgumentParser(description="Set Planning/CurrentPlan.json to an existing plan.")
    parser.add_argument("plan_id")
    parser.add_argument("--source", required=True)
    parser.add_argument("--reason", required=True)
    args = parser.parse_args()

    if not PLAN_ID_PATTERN.match(args.plan_id):
        raise SystemExit("PlanId must use PascalCase letters and numbers only.")

    root = Path(__file__).resolve().parents[1]
    target = root / "Plans" / args.plan_id
    if not target.is_dir():
        raise SystemExit(f"Plan does not exist: Planning/Plans/{args.plan_id}")

    data = {
        "schemaVersion": "1.0",
        "currentPlanId": args.plan_id,
        "currentPlanPath": f"Planning/Plans/{args.plan_id}",
        "updatedAt": datetime.now(timezone(timedelta(hours=8))).isoformat(timespec="seconds"),
        "source": args.source,
        "reason": args.reason,
    }
    (root / "CurrentPlan.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Current plan set to {args.plan_id}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
