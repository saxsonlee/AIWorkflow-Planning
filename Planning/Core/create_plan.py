import argparse
import json
import re
from datetime import datetime, timezone, timedelta
from pathlib import Path

import generate_plans_index
import planning_render


PLAN_ID_PATTERN = re.compile(r"^[A-Z][A-Za-z0-9]*$")


def main():
    parser = argparse.ArgumentParser(description="Create a Planning plan from the default template.")
    parser.add_argument("plan_id")
    parser.add_argument("--summary", default="")
    parser.add_argument("--status", default="pending", choices=["pending", "active", "done", "blocked", "deferred"])
    parser.add_argument("--set-current", action="store_true")
    args = parser.parse_args()

    if not PLAN_ID_PATTERN.match(args.plan_id):
        raise SystemExit("PlanId must use PascalCase letters and numbers only.")

    root = Path(__file__).resolve().parents[1]
    target = root / "Plans" / args.plan_id
    if target.exists():
        raise SystemExit(f"Plan already exists: {target.relative_to(root).as_posix()}")

    planning_render.write_plan_templates(target)
    _update_plans_json(root, args.plan_id, args.summary, args.status)
    generate_plans_index.main()

    if args.set_current:
        _write_current_plan(root, args.plan_id, "create_plan.py", "Created new plan with --set-current.")

    print(f"Created Planning/Plans/{args.plan_id}.")
    return 0


def _update_plans_json(root, plan_id, summary, status):
    path = root / "Plans/Plans.json"
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    plans = data.setdefault("plans", [])
    plans.append(
        {
            "planId": plan_id,
            "path": f"Planning/Plans/{plan_id}",
            "status": status,
            "summary": summary or f"{plan_id} planning task.",
            "updatedAt": _now(),
        }
    )
    plans.sort(key=lambda item: item["planId"])
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _write_current_plan(root, plan_id, source, reason):
    path = root / "CurrentPlan.json"
    data = {
        "schemaVersion": "1.0",
        "currentPlanId": plan_id,
        "currentPlanPath": f"Planning/Plans/{plan_id}",
        "updatedAt": _now(),
        "source": source,
        "reason": reason,
    }
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _now():
    return datetime.now(timezone(timedelta(hours=8))).isoformat(timespec="seconds")


if __name__ == "__main__":
    raise SystemExit(main())
