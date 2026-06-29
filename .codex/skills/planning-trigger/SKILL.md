---
name: planning-trigger
description: 当用户要求使用 Planning 固化、Planning 固化、固化计划、记录为计划、创建计划、梳理计划、拆任务、制定路线、继续下一项、查看当前步骤、维护 Roadmap / CurrentStep / Changelog，或任务明显包含多阶段协作时使用。
---

# Planning Trigger

本 skill 用于让 Codex 在计划任务中执行 Planning 流程，并维护对应计划目录下的 Roadmap / CurrentStep / Changelog。

## 强触发语

用户出现以下任一表达时，必须使用本 skill，并且必须落盘到 `Planning/`：

- 使用 Planning 固化这个计划
- 用 Planning 固化
- Planning 固化
- 固化计划
- 记录为计划
- 生成计划链路
- 创建计划
- 继续当前计划
- 继续 <PlanId> 计划
- 更新 Roadmap
- 更新 CurrentStep
- 更新 Changelog

强触发语出现后，不能只回复计划摘要，不能只在聊天中整理思路，必须创建或更新 `Roadmap.md`、`CurrentStep.md`、`Changelog.md` 中对应的文件。

如果 `Planning/` 已存在，优先使用现有工具创建或更新计划。如果 `Planning/` 不存在，但用户要求“使用 Planning 固化”或“创建计划”，应先创建最小 `Planning/` 结构，或在无法安全创建时明确说明阻塞原因。

完成后必须运行或建议运行：

```powershell
python Planning\Core\validate_planning.py
```

必须在最终回复列出写入文件和验证结果。最终回复必须在“验收结果”中列出写入文件和验证结果。若没有写入文件，不能声称已经使用 Planning 固化。

最终回复必须明确给出：

- PlanId: `Planning/Plans/<PlanId>/`
- PlanStatus: `pending` / `active` / `done` / `blocked` / `deferred`
- Roadmap: `Planning/Plans/<PlanId>/Roadmap.md`
- CurrentStepId: `StepNNN`
- CurrentStepStatus: `active` / `blocked` / `done` / `paused`
- CurrentStepSummary: 当前步骤一句话摘要
- CurrentStep: `Planning/Plans/<PlanId>/CurrentStep.md`
- Changelog: `Planning/Plans/<PlanId>/Changelog.md`
- Completed: 当前步骤已经满足的完成标准；如果没有，写 `None`
- NextStep: 下一步候选；如果当前步骤没有剩余内容，也必须从 Roadmap 或 CurrentStep 的“下一步候选”中给出建议
- 验证结果：执行过的验证命令及 pass / fail / blocked / skipped

如果只是查看或继续已有计划，也必须输出当前计划位置、当前计划状态、当前 `CurrentStep.md` 位置、当前步骤编号、当前步骤状态和下一步候选。

## 计划产物

默认结构：

```text
Planning/
  CurrentPlan.json
  Core/
  Plans/
```

每个计划任务的产物：

```text
Planning/Plans/Plans.json
Planning/Plans/Index.md
Planning/Plans/<PlanId>/Roadmap.md
Planning/Plans/<PlanId>/CurrentStep.md
Planning/Plans/<PlanId>/Changelog.md
```

## 应使用 Planning 的情况

- 用户要求梳理计划、拆任务、制定路线、规划顺序。
- 用户明确说“使用 Planning 固化”“Planning 固化”“固化计划”“记录为计划”。
- 用户询问下一步、继续下一项、当前做到哪一步。
- 用户要求维护 Roadmap、CurrentStep 或 Changelog。
- 当前任务明显包含多个阶段、多个文件、多个决策或跨轮协作。
- 当前任务处于讨论期、探索期、开源整理期或架构梳理期。

## 默认不使用 Planning 的情况

- 单步命令执行。
- 简短问答。
- 明确不需要记录计划产物的临时讨论。
- 已经进入项目自己的严格验收流程，且用户只要求运行验收。

## 使用规则

进入计划任务时，先确定当前请求归属哪个 `Planning/Plans/<PlanId>/`。

如果用户说“继续当前计划”，必须先读取：

```text
Planning/CurrentPlan.json
```

然后进入 `currentPlanPath` 指向的计划。

如果 `CurrentPlan.json` 缺失、为空或指向不存在的计划，不得猜测切换；应列出 `Planning/Plans/` 下的候选计划，请用户指定。

如果用户明确说“继续 <PlanId> 计划”，必须先确认 `Planning/Plans/<PlanId>/` 存在。存在时直接进入该计划，并立即更新 `Planning/CurrentPlan.json` 指向该计划；不存在时不得直接创建，除非用户明确表达创建意图。

创建、删除或重命名计划时，必须同步更新：

```text
Planning/Plans/Plans.json
Planning/Plans/Index.md
```

优先使用工具创建计划：

```powershell
python Planning\Core\create_plan.py <PlanId> --summary "<summary>" --set-current
```

优先使用工具切换当前计划：

```powershell
python Planning\Core\set_current_plan.py <PlanId> --source user --reason "<reason>"
```

如果手动修改了 `Plans/Plans.json`，运行：

```powershell
python Planning\Core\generate_plans_index.py
```

查看或切换 Changelog 地址显示：

```powershell
python Planning\Core\planning_settings.py show
python Planning\Core\planning_settings.py set changelog --show-address true --address "<address>"
python Planning\Core\planning_settings.py set changelog --show-address false
python Planning\Core\planning_settings.py changelog-heading
```

查看固定格式模板：

```powershell
python Planning\Core\planning_render.py template roadmap
python Planning\Core\planning_render.py template current-step
python Planning\Core\planning_render.py template changelog
```

PlanId 必须使用英文 PascalCase，只允许英文字母和数字，不使用空格、日期、下划线、连字符或中文。

如果没有合适计划，先建议使用工具创建新计划。固定格式由 Python renderer 输出，AI 只填充内容，不手写固定结构。`Planning/Core/Templates/Plan/` 是 renderer 输出的参考副本：

```text
Planning/Core/Templates/Plan/
```

确定计划后，先读取：

```text
Planning/Plans/<PlanId>/Roadmap.md
Planning/Plans/<PlanId>/CurrentStep.md
```

需要了解历史时再读取：

```text
Planning/Plans/<PlanId>/Changelog.md
```

如果 `Planning/` 不存在，先建议初始化 `Planning/Core/` 与 `Planning/Plans/<PlanId>/`，或在用户确认后创建。

## CurrentPlan 指针限制

`CurrentPlan.json` 是受限指针，不能因为 AI 判断相关就自动更新。

允许更新 `CurrentPlan.json` 的情况：

- 用户明确要求切换当前计划。
- 用户明确要求继续某个具名计划。这等同于把该计划设为当前计划。
- 用户明确要求创建新计划，并确认新计划成为当前计划。
- 当前计划完成后，用户确认进入另一个计划。

禁止更新 `CurrentPlan.json` 的情况：

- 仅因为 AI 判断某个计划可能相关。
- 用户只是询问、查看、比较某个计划。
- 用户只要求修改某个计划文件，但没有要求切换当前计划。
- 验证、测试或记录 Changelog 时。

每次更新 `CurrentPlan.json` 都必须写明 `source` 和 `reason`。

更新 Planning 结构后，应运行：

```powershell
python Planning\Core\validate_planning.py
```

## 流程

Planning 按以下流程推进：

```text
Capture -> Plan -> Select Step -> Execute -> Verify -> Record -> Decide Next
```

### Capture

判断用户请求是否属于计划任务。

### Plan

当整体目标、阶段、顺序、风险或暂缓项变化时，更新当前计划的 `Roadmap.md`。

`Roadmap.md` 必须保持计划链条输出风格，而不是阶段表格。固定格式由 Python renderer 输出：

```powershell
python Planning\Core\planning_render.py template roadmap
```

Roadmap 骨架包含 `## 最终目标`、`整体路线按以下顺序推进`、`## 计划链条`，后续阶段继续使用编号阶段展开。复杂说明、候选方案和长讨论应放到计划 `Notes/` 或正式设计文档中，不要堆进 Roadmap。

### Select Step

每次进入新步骤时，更新当前计划的 `CurrentStep.md`。`CurrentStep.md` 只保留当前一步。

`CurrentStep.md` 只保留当前动作卡，不承载长讨论。小标题统一使用中文：

```text
步骤
步骤编号
状态
为什么现在做
输入
输出
完成标准
验证方式
验证结果
工作笔记
下一步候选
阻塞项
```

长讨论、候选方案、调查记录和设计草案必须放到计划 `Notes/` 或正式设计文档中，再通过 `## 工作笔记` 链接回来。不要把 `Discussion Topics` 这类长讨论直接写进 `CurrentStep.md`。

`CurrentStep.md` 的动作卡固定格式由 Python renderer 输出：

```powershell
python Planning\Core\planning_render.py template current-step
```

### Execute

按当前计划 `CurrentStep.md` 的输入、输出和完成标准执行。

### Verify

按当前计划 `CurrentStep.md` 的验证方式进行验证。验证方式可以是测试、构建、静态检查、脚本输出、人工确认、文档审查、AITDD、AIWorkflow 或其他项目工具。

验证执行后，必须把实际验证结果写回当前计划 `CurrentStep.md` 的 `验证结果`。

`验证结果` 不能只保留 `pending`。它必须记录验证方式、执行命令或检查入口、结果、关键输出、报告路径或阻塞原因。

### Record

步骤完成后追加当前计划的 `Changelog.md`，只记录已经发生的事实和验证结果。

`Changelog.md` 的条目标题必须由 Python 输出，不能手写拼接。默认标题写到时分秒：

```text
## YYYY-MM-DD HH:mm:ss
```

生成 Changelog 标题：

```powershell
python Planning\Core\planning_settings.py changelog-heading
```

`Changelog.md` 的初始固定格式由 Python renderer 输出：

```powershell
python Planning\Core\planning_render.py template changelog
```

新增条目应使用记录当下的项目本地时间。迁移旧条目时，如果没有真实时分秒，只能用 `00:00:00` 作为未知时间占位，不要伪造具体执行时间。

地址信息是否显示由 `Core/Settings.json` 的 `changelog.showAddress` 字段控制，默认关闭。查看配置：

```powershell
python Planning\Core\planning_settings.py show
```

开启地址显示：

```powershell
python Planning\Core\planning_settings.py set changelog --show-address true --address "<address>"
```

关闭地址显示：

```powershell
python Planning\Core\planning_settings.py set changelog --show-address false
```

开启后只影响后续新增 Changelog 条目，不回写既有历史条目。关闭后，后续新增条目恢复为 `YYYY-MM-DD HH:mm:ss`。

### Decide Next

根据验证结果决定继续当前阶段、进入下一阶段、重排 Roadmap 或标记阻塞。

## 更新规则

- `Roadmap.md` 只在整体目标、阶段、顺序、范围、风险或暂缓项变化时更新。
- `CurrentStep.md` 每次进入新步骤时更新，只保留当前一步。
- `Changelog.md` 每次完成一个步骤后追加已经发生的事实和验证结果。
- 不把未来计划写进 `Changelog.md`。
- 不把历史流水账写进 `Roadmap.md`。
- 不让 `CurrentStep.md` 堆积多个已完成步骤。
- 如果验证失败或阻塞，不能把当前步骤记为完成。
- 如果 `验证结果` 仍是 `pending`，不能把当前步骤记为完成。
- `Changelog.md` 中的验证结果必须和 `CurrentStep.md` 的 `验证结果` 保持一致。
- 当步骤完成时，`Changelog.md` 必须记录当前步骤编号。

## 和验证工具的关系

Planning 负责协作计划和工作记忆。

验证可以来自测试、构建、静态检查、人工确认、脚本报告、AITDD、AIWorkflow 或其他项目工具。

当 `CurrentStep` 进入可验证交付时，应在 `CurrentStep.md` 写明验证方式，并在 `Changelog.md` 记录验证结果。

Planning 不要求所有任务都进入 AITDD。AITDD 只是可选验证方式之一。
