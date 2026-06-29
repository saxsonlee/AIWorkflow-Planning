# Planning

`Planning/` 是独立的计划与验证协作工具。

它不属于 AITDD，也不依赖 AIWorkflow。AITDD / AIWorkflow 只是可选验证方式之一。

## 结构

```text
Planning/
  CurrentPlan.json
  Core/
  Plans/
```

`Core/` 保存 Planning 流程规范、计划产物 renderer、模板参考副本、skill 和安装脚本。

`Plans/` 保存具体计划任务。每个计划任务一个目录：

```text
Planning/Plans/<PlanId>/
  Roadmap.md
  CurrentStep.md
  Changelog.md
```

`CurrentPlan.json` 保存当前默认计划指针，用于处理“继续当前计划”。

`Plans/Plans.json` 和 `Plans/Index.md` 保存计划列表，用于多计划候选展示和指针校验。

## 使用入口

详细规范见：

```text
Planning/Core/README.md
```

安装 `.codex/skills/planning-trigger/` 后，可用这些表达触发 Planning：

```text
使用 Planning 固化这个计划
Planning 固化
固化计划
记录为计划
继续当前计划
继续 <PlanId> 计划
```

这些表达要求必须落盘，不能只回复计划摘要；执行者应创建或更新 `Planning/Plans/<PlanId>/Roadmap.md`、`CurrentStep.md`、`Changelog.md`，并给出验证结果。

推荐使用工具创建新计划：

```powershell
python Planning\Core\create_plan.py <PlanId> --summary "<summary>" --set-current
```

新计划的 `Roadmap.md`、`CurrentStep.md` 和 `Changelog.md` 固定格式由 Python renderer 输出，AI 只填充内容：

```powershell
python Planning\Core\planning_render.py template roadmap
python Planning\Core\planning_render.py template current-step
python Planning\Core\planning_render.py template changelog
```

`Planning/Core/Templates/Plan/` 保存 renderer 输出的参考副本。生成后的计划目录位于 `Planning/Plans/<PlanId>/`。

如果 `CurrentPlan.json` 为空，必须先由用户指定计划，或创建并确认一个新计划。

## 验证

运行：

```powershell
python Planning\Core\validate_planning.py
```
