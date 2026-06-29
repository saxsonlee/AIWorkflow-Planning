import json
from pathlib import Path


def main():
    root = Path(__file__).resolve().parents[1]
    plans_json = root / "Plans/Plans.json"
    index_md = root / "Plans/Index.md"
    data = json.loads(plans_json.read_text(encoding="utf-8-sig"))
    lines = [
        "# Plans Index",
        "",
        "| PlanId | Status | Summary | Path |",
        "| --- | --- | --- | --- |",
    ]
    for plan in data.get("plans", []):
        lines.append(f"| {plan.get('planId', '')} | {plan.get('status', '')} | {plan.get('summary', '')} | {plan.get('path', '')} |")
    index_md.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Generated {index_md.relative_to(root).as_posix()}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
