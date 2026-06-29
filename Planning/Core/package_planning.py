import argparse
import json
import shutil
import zipfile
from pathlib import Path


EMPTY_CURRENT_PLAN = {
    "schemaVersion": "1.0",
    "currentPlanId": "",
    "currentPlanPath": "",
    "updatedAt": "",
    "source": "",
    "reason": "",
}

EMPTY_PLANS = {
    "schemaVersion": "1.0",
    "plans": [],
}

EMPTY_INDEX = """# Plans Index

| PlanId | Status | Summary | Path |
| --- | --- | --- | --- |
"""

RELEASE_README = """# Planning

## 简介

Planning 是一套面向 AI 协作的轻量计划工具，用 `Roadmap.md`、`CurrentStep.md` 和 `Changelog.md` 维护长期路线、当前步骤和已完成事实。

它独立于 AITDD / AIWorkflow。AITDD、AIWorkflow、测试、构建或人工审查都可以作为 Planning 的验证方式。

## 安装

将本发布包解压到目标项目根目录。解压后目标项目应包含：

```text
.codex/
Planning/
```

`.codex/skills/planning-trigger/` 是 Codex skill，用于让 AI 在需要计划协作时主动维护 Planning 文件。

`Planning/` 是工具本体和计划工作区，初始状态不包含任何具体计划。

安装后可运行：

```powershell
python Planning/Core/validate_planning.py
```

## 使用

创建计划时，可以直接对 AI 说：

```text
使用 Planning 固化这个计划
```

继续当前计划时，可以说：

```text
继续当前计划
```

继续指定计划时，可以说：

```text
继续 <PlanId> 计划
```

也可以手动创建计划：

```powershell
python Planning/Core/create_plan.py MyPlan --summary "Describe this plan." --set-current
```

Planning 的最终回复应包含当前计划位置、当前步骤状态、下一步候选和验证结果。
"""

EXCLUDED_NAMES = {"__pycache__"}
EXCLUDED_SUFFIXES = {".pyc"}


def main():
    parser = argparse.ArgumentParser(description="Create a clean Planning release package.")
    parser.add_argument(
        "--output-dir",
        default="",
        help="Directory that will receive Planning/ and Planning.zip. Defaults to Planning/Dist.",
    )
    args = parser.parse_args()

    source_root = Path(__file__).resolve().parents[1]
    output_dir = Path(args.output_dir).resolve() if args.output_dir else source_root / "Dist"
    release_root = output_dir / "Release"
    planning_dir = release_root / "Planning"
    zip_path = output_dir / "Planning.zip"

    _ensure_safe_release_root(source_root, release_root)
    _reset_output(release_root, zip_path)
    _write_release_readme(release_root)
    _copy_release_tree(source_root, planning_dir)
    _write_empty_state(planning_dir)
    _copy_skill(source_root, release_root)
    _create_zip(release_root, zip_path)

    print(f"Release directory: {release_root}")
    print(f"Release zip: {zip_path}")
    return 0


def _ensure_safe_release_root(source_root, release_root):
    source = source_root.resolve()
    target = release_root.resolve()
    if target == source:
        raise SystemExit("Refusing to overwrite the source Planning directory.")


def _reset_output(release_root, zip_path):
    if release_root.exists():
        shutil.rmtree(release_root)
    if zip_path.exists():
        zip_path.unlink()
    release_root.parent.mkdir(parents=True, exist_ok=True)


def _write_release_readme(release_root):
    release_root.mkdir(parents=True, exist_ok=True)
    (release_root / "README.md").write_text(RELEASE_README, encoding="utf-8")


def _copy_release_tree(source_root, package_dir):
    package_dir.mkdir(parents=True, exist_ok=False)
    _copy_file(source_root / "README.md", package_dir / "README.md")
    _copy_directory(source_root / "Core", package_dir / "Core")


def _write_empty_state(package_dir):
    (package_dir / "CurrentPlan.json").write_text(
        json.dumps(EMPTY_CURRENT_PLAN, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    plans_dir = package_dir / "Plans"
    plans_dir.mkdir(parents=True, exist_ok=False)
    (plans_dir / "Plans.json").write_text(
        json.dumps(EMPTY_PLANS, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    (plans_dir / "Index.md").write_text(EMPTY_INDEX, encoding="utf-8")


def _copy_skill(source_root, release_root):
    source = source_root / "Core/planning-trigger"
    target = release_root / ".codex/skills/planning-trigger"
    _copy_directory(source, target)


def _copy_directory(source, target):
    target.mkdir(parents=True, exist_ok=False)
    for item in source.iterdir():
        if _is_excluded(item):
            continue
        destination = target / item.name
        if item.is_dir():
            _copy_directory(item, destination)
        else:
            _copy_file(item, destination)


def _copy_file(source, target):
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, target)


def _is_excluded(path):
    return path.name in EXCLUDED_NAMES or path.suffix in EXCLUDED_SUFFIXES


def _create_zip(release_root, zip_path):
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for file_path in sorted(path for path in release_root.rglob("*") if path.is_file()):
            archive.write(file_path, file_path.relative_to(release_root).as_posix())


if __name__ == "__main__":
    raise SystemExit(main())
