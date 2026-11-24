# Planning
此项目已合并至AIWorkFlow，后续不再维护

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
