import json
import re
import sys
from pathlib import Path


PLAN_ID_PATTERN = re.compile(r"^[A-Z][A-Za-z0-9]*$")
STEP_ID_PATTERN = re.compile(r"^Step[0-9]{3}$")
VALID_PLAN_STATUS = {"pending", "active", "done", "blocked", "deferred"}
VALID_STEP_STATUS = {"active", "blocked", "done", "paused"}
VALID_VERIFY_STATUS = {"pending", "pass", "fail", "blocked", "skipped"}


def main():
    root = _planning_root()
    errors = []

    _validate_required_files(root, errors)
    _validate_settings(root, errors)
    plans_index = _load_json(root / "Plans/Plans.json", errors)
    current_plan = _load_json(root / "CurrentPlan.json", errors)

    plan_ids = _validate_plans_index(root, plans_index, errors)
    _validate_index_md(root, plans_index, errors)
    _validate_current_plan(root, current_plan, plan_ids, errors)
    _validate_plan_directories(root, plan_ids, errors)

    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1

    print("Planning validation passed.")
    return 0


def _planning_root():
    return Path(__file__).resolve().parents[1]


def _validate_required_files(root, errors):
    required = [
        "README.md",
        "CurrentPlan.json",
        "Core/README.md",
        "Core/Settings.json",
        "Core/Templates/CurrentPlan.json",
        "Core/Templates/Plan/Roadmap.md",
        "Core/Templates/Plan/CurrentStep.md",
        "Core/Templates/Plan/Changelog.md",
        "Core/planning-trigger/SKILL.md",
        "Core/create_plan.py",
        "Core/set_current_plan.py",
        "Core/planning_settings.py",
        "Core/planning_render.py",
        "Core/generate_plans_index.py",
        "Core/validate_planning.py",
        "Plans/Plans.json",
        "Plans/Index.md",
    ]
    for relative in required:
        if not (root / relative).is_file():
            errors.append(f"missing required file: {relative}")


def _load_json(path, errors):
    if not path.is_file():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except Exception as exc:
        errors.append(f"invalid json: {_display(path)}: {exc}")
        return None


def _validate_plans_index(root, data, errors):
    if not isinstance(data, dict):
        errors.append("Plans/Plans.json must be an object.")
        return set()
    plans = data.get("plans")
    if not isinstance(plans, list):
        errors.append("Plans/Plans.json field plans must be a list.")
        return set()

    plan_ids = set()
    for index, item in enumerate(plans):
        if not isinstance(item, dict):
            errors.append(f"Plans/Plans.json plans[{index}] must be an object.")
            continue
        plan_id = item.get("planId", "")
        path = item.get("path", "")
        status = item.get("status", "")
        if not PLAN_ID_PATTERN.match(plan_id):
            errors.append(f"invalid PlanId: {plan_id}")
        if plan_id in plan_ids:
            errors.append(f"duplicate PlanId: {plan_id}")
        plan_ids.add(plan_id)
        expected_path = f"Planning/Plans/{plan_id}"
        if path != expected_path:
            errors.append(f"{plan_id} path must be {expected_path}, got {path}")
        if status not in VALID_PLAN_STATUS:
            errors.append(f"{plan_id} status must be one of {sorted(VALID_PLAN_STATUS)}, got {status}")
        if not (root / "Plans" / plan_id).is_dir():
            errors.append(f"{plan_id} directory does not exist.")
    return plan_ids


def _validate_current_plan(root, data, plan_ids, errors):
    if not isinstance(data, dict):
        errors.append("CurrentPlan.json must be an object.")
        return
    for field in ["schemaVersion", "currentPlanId", "currentPlanPath", "updatedAt", "source", "reason"]:
        if field not in data:
            errors.append(f"CurrentPlan.json missing field: {field}")

    plan_id = data.get("currentPlanId", "")
    plan_path = data.get("currentPlanPath", "")
    if not plan_id and not plan_path:
        return
    if not PLAN_ID_PATTERN.match(plan_id):
        errors.append(f"CurrentPlan.json currentPlanId is invalid: {plan_id}")
        return
    if plan_id not in plan_ids:
        errors.append(f"CurrentPlan.json points to unknown plan: {plan_id}")
    expected_path = f"Planning/Plans/{plan_id}"
    if plan_path != expected_path:
        errors.append(f"CurrentPlan.json currentPlanPath must be {expected_path}, got {plan_path}")
    if not (root / "Plans" / plan_id).is_dir():
        errors.append(f"CurrentPlan.json target does not exist: {plan_path}")


def _validate_settings(root, errors):
    path = root / "Core/Settings.json"
    data = _load_json(path, errors)
    if not isinstance(data, dict):
        errors.append("Core/Settings.json must be an object.")
        return
    if data.get("schemaVersion") != "1.0":
        errors.append("Core/Settings.json schemaVersion must be 1.0.")
    changelog = data.get("changelog")
    if not isinstance(changelog, dict):
        errors.append("Core/Settings.json changelog must be an object.")
        return
    if changelog.get("timeFormat") != "YYYY-MM-DD HH:mm:ss":
        errors.append("Core/Settings.json changelog.timeFormat must be YYYY-MM-DD HH:mm:ss.")
    show_address = changelog.get("showAddress")
    if not isinstance(show_address, bool):
        errors.append("Core/Settings.json changelog.showAddress must be a boolean.")
    address = changelog.get("address", "")
    if not isinstance(address, str):
        errors.append("Core/Settings.json changelog.address must be a string.")
    if show_address is False and address:
        errors.append("Core/Settings.json changelog.address must be empty when showAddress is false.")
    if show_address is True and not address:
        errors.append("Core/Settings.json changelog.address is required when showAddress is true.")


def _validate_plan_directories(root, plan_ids, errors):
    plan_root = root / "Plans"
    if not plan_root.is_dir():
        errors.append("Plans directory does not exist.")
        return

    for item in plan_root.iterdir():
        if not item.is_dir():
            continue
        plan_id = item.name
        if not PLAN_ID_PATTERN.match(plan_id):
            errors.append(f"plan directory has invalid PlanId: {plan_id}")
        if plan_id not in plan_ids:
            errors.append(f"plan directory missing from Plans.json: {plan_id}")
        _validate_plan_files(item, errors)


def _validate_plan_files(plan_dir, errors):
    required = ["Roadmap.md", "CurrentStep.md", "Changelog.md"]
    for name in required:
        if not (plan_dir / name).is_file():
            errors.append(f"{plan_dir.name} missing {name}")
    current = plan_dir / "CurrentStep.md"
    changelog = plan_dir / "Changelog.md"
    if current.is_file():
        text = current.read_text(encoding="utf-8-sig")
        _require_text(current, text, "## 验证结果", errors)
        _require_text(current, text, "Result: pending / pass / fail / blocked / skipped", errors)
        _validate_current_step_status(current, text, changelog, errors)


def _validate_current_step_status(path, text, changelog_path, errors):
    step_id = _section_first_value(text, "步骤编号")
    if not step_id:
        errors.append(f"{_display(path)} missing 步骤编号.")
    elif not STEP_ID_PATTERN.match(step_id):
        errors.append(f"{_display(path)} 步骤编号 must match StepNNN, got {step_id}")

    status = _section_first_value(text, "状态")
    if status and status not in VALID_STEP_STATUS:
        errors.append(f"{_display(path)} 状态 must be one of {sorted(VALID_STEP_STATUS)}, got {status}")

    verify_status = _verification_result_value(text)
    if verify_status and verify_status not in VALID_VERIFY_STATUS:
        errors.append(f"{_display(path)} 验证结果 status must be one of {sorted(VALID_VERIFY_STATUS)}, got {verify_status}")
    if status == "done" and verify_status == "pending":
        errors.append(f"{_display(path)} cannot be done while 验证结果 is pending.")
    if status == "done" and changelog_path.is_file() and step_id:
        changelog = changelog_path.read_text(encoding="utf-8-sig")
        if step_id not in changelog:
            errors.append(f"{_display(changelog_path)} must include completed StepId {step_id}.")


def _validate_index_md(root, data, errors):
    if not isinstance(data, dict):
        return
    index_path = root / "Plans/Index.md"
    if not index_path.is_file():
        return
    expected_lines = [
        "# Plans Index",
        "",
        "| PlanId | Status | Summary | Path |",
        "| --- | --- | --- | --- |",
    ]
    for plan in data.get("plans", []):
        expected_lines.append(f"| {plan.get('planId', '')} | {plan.get('status', '')} | {plan.get('summary', '')} | {plan.get('path', '')} |")
    expected = "\n".join(expected_lines) + "\n"
    actual = index_path.read_text(encoding="utf-8-sig")
    if actual != expected:
        errors.append("Plans/Index.md is out of sync with Plans/Plans.json. Run Core/generate_plans_index.py.")


def _section_first_value(text, section):
    marker = f"## {section}"
    start = text.find(marker)
    if start < 0:
        return ""
    body = text[start + len(marker):]
    next_section = body.find("\n## ")
    if next_section >= 0:
        body = body[:next_section]
    for line in body.splitlines():
        stripped = line.strip()
        if stripped and not stripped.startswith("Allowed "):
            return stripped.lstrip("- ").strip()
    return ""


def _verification_result_value(text):
    marker = "## 验证结果"
    start = text.find(marker)
    if start < 0:
        return ""
    body = text[start + len(marker):]
    next_section = body.find("\n## ")
    if next_section >= 0:
        body = body[:next_section]
    for line in body.splitlines():
        stripped = line.strip()
        if stripped.startswith("- Result:"):
            return stripped.split(":", 1)[1].strip().split(" / ")[0]
    for line in body.splitlines():
        stripped = line.strip()
        if stripped.startswith("- ") and stripped[2:] in VALID_VERIFY_STATUS:
            return stripped[2:]
    return ""


def _require_text(path, text, expected, errors):
    if expected not in text:
        errors.append(f"{_display(path)} missing text: {expected}")


def _display(path):
    try:
        return path.relative_to(_planning_root()).as_posix()
    except ValueError:
        return path.as_posix()


if __name__ == "__main__":
    raise SystemExit(main())
