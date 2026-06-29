import argparse
import sys
from pathlib import Path


ROADMAP_TEMPLATE = """# <PlanName> 完整计划链条

## 最终目标

描述这个计划最终要达成的结果，以及为什么需要按多阶段推进。

整体路线按以下顺序推进：

```text
先确认边界 -> 再建立最小闭环 -> 再扩展能力 -> 再验证收口
```

## 计划链条

阶段状态可使用：`pending`、`active`、`done`、`blocked`、`deferred`。

### 1. 第一阶段名称

状态：`pending`

- 本阶段要解决的问题。
- 本阶段需要产出的内容。
- 完成标准：第一阶段有清晰输出，并能被验证。

### 2. 第二阶段名称

状态：`pending`

- 本阶段要解决的问题。
- 本阶段需要产出的内容。
- 完成标准：第二阶段可以接上第一阶段继续推进。

## 暂缓

- 明确暂时不做、但后续可能回来的事项。

## 风险

- 可能改变路线、顺序或范围的未知项。

## 下一步

写出下一步建议进入的阶段或当前步骤。
"""


CURRENT_STEP_TEMPLATE = """# 当前步骤

## 步骤

描述当前正在推进的一步。

## 步骤编号

Step001

步骤编号必须在同一计划内保持稳定；步骤完成后，`Changelog.md` 中也应记录这个编号。

## 状态

active

允许状态值：`active`、`blocked`、`done`、`paused`。

## 为什么现在做

说明为什么这一步是当前最有用的推进动作。

## 输入

- 本步需要的文件、决策、用户请求或假设。

## 输出

- 本步应该产出的文件、决策或结果。

## 完成标准

- 明确说明哪些条件满足后，本步骤可以认为完成。

## 验证方式

- 用于验证本步的检查、测试、审查或验收命令。

## 验证结果

- pending

验证后必须填写：

- Method:
- Command or Entry:
- Result: pending / pass / fail / blocked / skipped
- Evidence:
- Notes:

## 工作笔记

- 长讨论、调查记录、候选方案或设计草案放入 `Planning/Plans/<PlanId>/Notes/`，并在这里链接。

## 下一步候选

- 本步完成后可能进入的下一步。

## 阻塞项

- 当前阻塞项；如果没有，写 `None`。
"""


CHANGELOG_TEMPLATE = """# Changelog

## Unreleased

### Added

- Planning artifacts initialized.

### Changed

- No changes yet.

### Verified

- No verification yet.

### Notes

- Record completed facts here. Do not use this file for future plans.
"""


TEMPLATES = {
    "roadmap": ROADMAP_TEMPLATE,
    "current-step": CURRENT_STEP_TEMPLATE,
    "changelog": CHANGELOG_TEMPLATE,
}

TEMPLATE_FILES = {
    "roadmap": "Roadmap.md",
    "current-step": "CurrentStep.md",
    "changelog": "Changelog.md",
}


def render_template(name):
    if name not in TEMPLATES:
        raise ValueError(f"Unknown template: {name}")
    return TEMPLATES[name]


def write_plan_templates(target):
    target_path = Path(target)
    target_path.mkdir(parents=True, exist_ok=False)
    for template_name, file_name in TEMPLATE_FILES.items():
        (target_path / file_name).write_text(render_template(template_name), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="Render Planning fixed-format templates.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    template_parser = subparsers.add_parser("template", help="Print a single template.")
    template_parser.add_argument("name", choices=sorted(TEMPLATES))

    args = parser.parse_args()

    if args.command == "template":
        sys.stdout.buffer.write(render_template(args.name).encode("utf-8"))
        return 0

    parser.error(f"Unknown command: {args.command}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
