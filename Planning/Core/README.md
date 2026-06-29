# Planning

`Planning/` 用于为项目提供轻量计划流程和验证协作能力。

它不是 AITDD 的一环，也不依赖 AIWorkflow。AITDD 只是可选的验证方式之一。

Planning 负责把一个或多个多步骤任务从“意图”推进到“可验证完成”，并让过程可恢复、可继续、可审计。

## 结构

```text
Planning/
  README.md
  CurrentPlan.json
  Core/
    README.md
    Templates/
      CurrentPlan.json
      Plan/
        Roadmap.md
        CurrentStep.md
        Changelog.md
    planning-trigger/
      SKILL.md
    Settings.json
    create_plan.py
    set_current_plan.py
    planning_settings.py
    planning_render.py
    generate_plans_index.py
    validate_planning.py
    find_codex_skills.bat
    find_codex_skills.sh
  Plans/
    Plans.json
    Index.md
    <PlanId>/
      Roadmap.md
      CurrentStep.md
      Changelog.md
```

`Core/` 保存 Planning 流程规范、计划产物 renderer、模板参考副本、skill 和安装脚本。

根入口说明位于 `Planning/README.md`。

`Plans/` 保存具体计划任务。一个计划任务一个目录，每个目录都有自己的 `Roadmap.md`、`CurrentStep.md` 和 `Changelog.md`。

`Plans/Plans.json` 和 `Plans/Index.md` 保存计划索引，用于列出候选计划和校验计划目录。

`CurrentPlan.json` 保存当前默认计划指针。它只用于回答“继续当前计划”时应该进入哪个 `Plans/<PlanId>/`。

默认 `CurrentPlan.json` 可以为空。空指针表示尚未选择当前计划。

## 核心模型

每个计划任务由三类状态产物组成：

```text
Roadmap     Future：整体目标、阶段顺序、风险、暂缓项
CurrentStep Present：当前一步、输入、输出、完成标准、验证方式
Changelog   Past：已完成事实、影响范围、验证结果
```

三者共同形成计划流程：

```text
Capture
  -> Plan
    -> Select Step
      -> Execute
        -> Verify
          -> Record
            -> Decide Next
```

## 流程阶段

### 1. Capture

识别用户请求是否属于计划任务。

进入 Planning 的典型情况：

- 用户要求梳理计划、拆任务、制定路线、规划顺序。
- 用户明确说“使用 Planning 固化这个计划”“Planning 固化”“固化计划”“记录为计划”。
- 用户询问下一步、继续下一项、当前做到哪一步。
- 当前任务包含多个阶段、多个文件、多个决策或跨轮协作。
- 当前任务处于讨论期、探索期、开源整理期或架构梳理期。

不进入 Planning 的典型情况：

- 单步命令执行。
- 简短问答。
- 用户明确不希望记录计划产物。
- 用户只要求运行某个既有验证或验收。

如果用户说“继续当前计划”，读取 `CurrentPlan.json`，进入其中指向的 `Plans/<PlanId>/`。如果 `CurrentPlan.json` 为空或目标不存在，不得猜测切换；应列出候选计划并请用户指定。

如果用户明确说“继续 <PlanId> 计划”，必须先确认 `Planning/Plans/<PlanId>/` 存在。存在时直接进入该计划，并立即更新 `CurrentPlan.json` 指向该计划；不存在时不得直接创建，除非用户明确表达创建意图。

当用户使用“使用 Planning 固化”这类强触发语时，不能只回复计划摘要，不能只在聊天中整理思路。执行者必须落盘，创建或更新 `Roadmap.md`、`CurrentStep.md`、`Changelog.md` 中对应的文件，并在最终回复列出写入文件和验证结果。

最终回复必须明确给出当前计划位置和当前步骤位置，至少包含：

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

### 2. Plan

当整体目标、阶段顺序、范围、风险或暂缓项发生变化时，更新 `Roadmap.md`。

`Roadmap.md` 只回答：

- 整体目标是什么？
- 分成哪些阶段？
- 每个阶段完成标准是什么？
- 当前阶段状态是什么？
- 哪些事情暂缓？
- 下一步建议是什么？

不要把执行流水账写进 `Roadmap.md`。

`Roadmap.md` 的默认输出风格应保持为计划链条，而不是阶段表格。固定格式由 Python renderer 输出，AI 只填充内容，不手写固定结构：

```powershell
python Planning\Core\planning_render.py template roadmap
```

Roadmap 骨架包含 `## 最终目标`、`整体路线按以下顺序推进`、`## 计划链条`，后续阶段继续使用编号阶段展开。阶段状态可以写在阶段标题下方，不强制使用表格。复杂说明、候选方案和长讨论应放到计划 `Notes/` 或正式设计文档中，不要堆进 Roadmap。

### 3. Select Step

每次进入新步骤时，更新 `CurrentStep.md`。

`CurrentStep.md` 只回答：

- 当前一步是什么？
- 为什么现在做这一步？
- 需要哪些输入？
- 本步应该产出什么？
- 怎样算完成？
- 用什么方式验证？
- 完成后可能进入哪些下一步？
- 当前是否阻塞？

`CurrentStep.md` 只保留当前一步，不堆积已完成历史。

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

`CurrentStep.md` 的固定动作卡格式由 Python renderer 输出，AI 只填充当前一步内容：

```powershell
python Planning\Core\planning_render.py template current-step
```

### 4. Execute

按 `CurrentStep.md` 的输入、输出和完成标准执行。

执行过程中如果发现阶段顺序或目标需要变化，应回到 `Plan` 更新 `Roadmap.md`。

执行过程中如果发现当前步骤不可继续，应更新 `CurrentStep.md` 的 `Blockers`，并给出下一步候选。

### 5. Verify

每个可交付步骤都应明确验证方式。

验证方式可以是：

- 自动测试
- 构建
- 静态检查
- 脚本输出
- 人工确认
- 文档审查
- AITDD / AIWorkflow
- 其他项目工具

Planning 不强制使用 AITDD。AITDD 只是验证方式之一。

验证执行后，必须把实际验证结果写回 `CurrentStep.md` 的 `验证结果`。

`验证结果` 不能只保留 `pending`。它必须记录以下信息：

- 验证方式
- 执行命令或检查入口
- 结果：pass / fail / blocked / skipped
- 关键输出、报告路径或阻塞原因

如果暂时无法验证，应在 `CurrentStep.md` 的 `验证结果` 写明 `blocked` 或 `skipped` 及原因，并在 `Changelog.md` 记录未验证状态。

### 6. Record

步骤完成后，追加 `Changelog.md`。

`Changelog.md` 的条目标题必须由 Python 输出，不能手写拼接。默认标题写到时分秒：

```text
## YYYY-MM-DD HH:mm:ss
```

生成 Changelog 标题：

```powershell
python Planning\Core\planning_settings.py changelog-heading
```

`Changelog.md` 的初始固定格式也由 Python renderer 输出，AI 后续只追加已经完成的事实：

```powershell
python Planning\Core\planning_render.py template changelog
```

新增条目应使用记录当下的项目本地时间。迁移旧条目时，如果没有真实时分秒，只能用 `00:00:00` 作为未知时间占位，不要伪造具体执行时间。

地址信息是否显示由 `Core/Settings.json` 的 `changelog.showAddress` 控制，默认关闭：

```json
{
  "changelog": {
    "showAddress": false,
    "address": ""
  }
}
```

查看配置：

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

`Changelog.md` 只记录已经发生的事实：

- 完成了什么？
- 改了什么？
- 影响范围是什么？
- 做了哪些验证？
- 还有哪些注意事项？

不要把未来计划写进 `Changelog.md`。

### 7. Decide Next

完成记录后，根据结果决定下一步：

- 当前阶段未完成：选择同一阶段的下一步，更新 `CurrentStep.md`。
- 当前阶段已完成：更新 `Roadmap.md` 中该阶段状态，并选择下一阶段。
- 目标或范围变化：回到 `Plan` 重排 Roadmap。
- 出现阻塞：更新 `CurrentStep.md` 的 `Blockers`，并在 `Roadmap.md` 风险区记录影响。

## 产物

```text
Planning/Plans/<PlanId>/
  Roadmap.md
  CurrentStep.md
  Changelog.md
```

`Roadmap.md` 面向未来，记录目标、阶段、顺序、暂缓项和风险。

`CurrentStep.md` 面向现在，只记录当前正在推进的一步、完成标准和验证方式。

`Changelog.md` 面向过去，只追加已经完成的事实、影响范围和验证结果。

## 状态规则

`Roadmap.md` 中的阶段状态使用：

```text
pending
active
done
blocked
deferred
```

`CurrentStep.md` 中的当前步骤状态使用：

```text
active
blocked
done
paused
```

`Changelog.md` 不维护状态机，只追加事实。

## 更新规则

1. 启动计划任务时，先确定或创建 `Plans/<PlanId>/`。
2. 先读该计划的 `Roadmap.md` 和 `CurrentStep.md`。
3. 需要了解历史时，再读该计划的 `Changelog.md`。
4. 改变整体目标、阶段、顺序、风险或暂缓项时，更新该计划的 `Roadmap.md`。
5. 进入新步骤时，更新该计划的 `CurrentStep.md`。
6. 完成步骤后，追加该计划的 `Changelog.md`。
7. 如果本步需要验证，在 `CurrentStep.md` 写明验证方式。
8. 验证执行后，必须把实际验证结果写入 `CurrentStep.md` 的 `验证结果`。
9. 完成步骤后，在 `Changelog.md` 记录同一份验证结果。
10. 如果 `验证结果` 仍是 `pending`，或者验证结果为 `fail` / `blocked`，不能把步骤记为完成。

## CurrentPlan 指针规则

`CurrentPlan.json` 是受限指针，不能随意更新。

允许更新 `CurrentPlan.json` 的情况：

- 用户明确要求切换当前计划，例如“切换到 AITDDPlanSplit 计划”。
- 用户明确要求继续某个具名计划，例如“继续 AITDDPlanSplit 计划”。这等同于把该计划设为当前计划。
- 用户明确要求创建新计划，并确认新计划成为当前计划。
- 当前计划完成后，用户确认进入另一个计划。

禁止更新 `CurrentPlan.json` 的情况：

- 仅因为 AI 判断某个计划“可能相关”。
- 用户只是询问、查看、比较某个计划。
- 用户只要求修改某个计划文件，但没有要求切换当前计划。
- 验证、测试或记录 Changelog 时。

当用户说“继续当前计划”时：

1. 读取 `Planning/CurrentPlan.json`。
2. 确认 `currentPlanPath` 存在。
3. 读取该计划的 `Roadmap.md` 和 `CurrentStep.md`。
4. 如果指针缺失或目标不存在，不得猜测切换；应列出 `Planning/Plans/` 下的候选计划，请用户指定。

当用户说“继续 <PlanId> 计划”时：

1. 检查 `Planning/Plans/<PlanId>/` 是否存在。
2. 如果存在，更新 `CurrentPlan.json` 并进入该计划。
3. 如果不存在，不得直接创建；应提示该计划不存在，并询问是否创建。

`CurrentPlan.json` 每次更新都必须写明：

```text
currentPlanId
currentPlanPath
updatedAt
source
reason
```

## 创建新计划

新计划的三件套固定格式由 Python renderer 输出：

```powershell
python Planning\Core\planning_render.py template roadmap
python Planning\Core\planning_render.py template current-step
python Planning\Core\planning_render.py template changelog
```

`Planning/Core/Templates/Plan/` 保存 renderer 输出的参考副本，便于人工查看和校验；它不是 AI 手写结构的源头。

生成后的计划目录位于：

```text
Planning/Plans/<PlanId>/
```

`<PlanId>` 应简短、稳定、可读，例如：

```text
Planning/Plans/OpenSourceRelease/
Planning/Plans/RenderingRefactor/
Planning/Plans/DocsCleanup/
```

`<PlanId>` 命名规则：

- 使用英文 PascalCase。
- 只允许英文字母和数字。
- 不使用空格、日期、下划线、连字符或中文。
- 不使用 `Temp`、`Test`、`NewPlan`、`Plan1` 这类临时名。
- 不把步骤名写进 PlanId，例如不要使用 `OpenSourceStep3`。

创建、删除或重命名计划时，必须同步更新：

```text
Planning/Plans/Plans.json
Planning/Plans/Index.md
```

推荐使用工具创建计划：

```powershell
python Planning\Core\create_plan.py OpenSourceRelease --summary "Prepare open source release." --set-current
```

推荐使用工具切换当前计划：

```powershell
python Planning\Core\set_current_plan.py OpenSourceRelease --source user --reason "Continue OpenSourceRelease plan."
```

推荐使用工具查看或切换 Changelog 地址显示：

```powershell
python Planning\Core\planning_settings.py show
python Planning\Core\planning_settings.py set changelog --show-address true --address "<address>"
python Planning\Core\planning_settings.py set changelog --show-address false
python Planning\Core\planning_settings.py changelog-heading
```

如果手动修改了 `Plans/Plans.json`，使用工具生成索引：

```powershell
python Planning\Core\generate_plans_index.py
```

## 验证 Planning

运行：

```powershell
python Planning\Core\validate_planning.py
```

该脚本检查：

- `CurrentPlan.json` 字段和指针目标。
- `Plans/Plans.json` 与实际 `Plans/<PlanId>/` 目录一致。
- PlanId 命名规则。
- `Core/Settings.json` 使用合法结构。
- 每个计划都有 `Roadmap.md`、`CurrentStep.md`、`Changelog.md`。
- `CurrentStep.md` 包含 `验证结果` 结构。
- `CurrentStep.md` 包含合法步骤编号。
- 步骤为 `done` 时，`验证结果` 不能仍是 `pending`。
- 步骤为 `done` 时，`Changelog.md` 必须包含对应步骤编号。
- `Plans/Index.md` 必须和 `Plans/Plans.json` 同步。

## Skill 安装

`planning-trigger` skill 用于让 Codex 在计划任务中主动维护三件套。

安装后，可用以下表达触发落盘式计划维护：

```text
使用 Planning 固化这个计划
Planning 固化
固化计划
记录为计划
继续当前计划
继续 <PlanId> 计划
```

这些表达要求必须落盘；不能只回复计划摘要。

Windows 下在当前目录运行：

```bat
find_codex_skills.bat
```

Linux / macOS 下在当前目录运行：

```sh
sh find_codex_skills.sh
```

脚本会定位项目级和用户级 Codex `skills` 目录，并打印复制命令。

优先使用项目安装：

```text
<project>/.codex/skills/planning-trigger/
```

如果多个项目使用同一套计划规范，也可以使用用户安装：

```text
Windows: %USERPROFILE%/.codex/skills/planning-trigger/
Linux/macOS: ~/.codex/skills/planning-trigger/
```

## 边界

`Planning/` 负责计划和协作记忆。

验证可以来自测试、构建、静态检查、人工确认、脚本报告、AITDD、AIWorkflow 或其他项目工具。

如果某个 `CurrentStep` 进入可验证交付，应在 `CurrentStep.md` 中写明采用哪一种验证方式，并把实际验证结果写入 `验证结果`。随后再在 `Changelog.md` 中记录同一份验证结果。

Planning 只记录计划和验证事实，不要求所有任务都进入 AITDD。
