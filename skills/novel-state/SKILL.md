---
name: "novel-state"
description: "Updates story runtime state and short-term memory. MUST invoke after chapter retro is finalized or when user asks to sync active facts, debts, or constraints."
---

# Novel State

用于小说项目的轻量状态层维护技能。它不负责策划，也不负责写正文；它负责把章节 `retro.md` 里的已确认事实，汇总进全局运行时状态、短期记忆、债务追踪、章节提交日志和轻量检索入口，防止后续写作失忆。

## Hard Trigger Rule

- 当某一章完成 `review.md` 并确认要进入连续写作时，必须调用本技能同步状态。
- 当用户要求“同步状态”“更新最近事实”“整理当前伏笔/债务/人物状态”时，必须调用本技能。
- 不允许只改了章节文件却完全不更新全局状态层。

## 何时触发

出现以下任一情况时，优先调用本技能：

- 某一章的 `retro.md` 已经补完，需要把事实沉到全局。
- 用户要求查看当前故事运行到哪、哪些伏笔未兑现、哪些人物状态容易忘。
- 连续写多章后，需要压缩最近 5-10 章的工作记忆。
- `novel-write` 完成章节闭环后，需要更新整套投影层：`notes/story_state.md`、`notes/memory_scratchpad.md`、`notes/hook_debts.md`、`notes/chapter_commits.md`、`notes/dashboard.md`、`notes/rag_index.md`。

以下场景不要只用本技能：

- 要改章纲、改设定、改世界规则：先用 `novel-consistency`
- 要写正文或章节配套文件：先用 `novel-write`

## 维护对象

本技能默认维护以下文件：

- `notes/story_state.md`
- `notes/memory_scratchpad.md`
- `notes/hook_debts.md`
- `notes/chapter_commits.md`
- `notes/dashboard.md`
- `notes/rag_index.md`

必要时还应读取：

- 目标章节的 `retro.md`
- 必要时读取对应章节的 `review.md`、`draft.md`
- `outline/03_plot/chapter_plan.md`
- `outline/03_plot/timeline.md`
- `outline/02_characters/characters.md`
- `outline/02_characters/relationship_map.md`

## 固定工作流

### 1. 先判定本次更新范围

先判断这次是：

- 单章状态回写
- 多章短期记忆压缩
- 伏笔 / 债务盘点
- 人物状态刷新
- 开篇总状态初始化

不要在没判定范围时直接覆盖状态文件。

### 2. 先读章节 retro，再抽事实

从 `retro.md` 中优先抽取：

- 本章已经发生的事实
- 人物状态变化
- 关系变化
- 伏笔新增
- 伏笔兑现
- 尚未解决的问题
- 后续不能违背的约束

如果 `retro.md` 为空或明显不完整，不要硬写状态；应先提示需要补 `retro.md`。

### 3. 区分长状态、短记忆与其他投影

写入 `notes/story_state.md` 的，必须是：

- 对后续多章都成立的运行时事实
- 当前公开局面与隐藏张力
- 当前人物运行时状态
- 当前不能违背的约束
- 当前未兑现的重要债务

写入 `notes/memory_scratchpad.md` 的，必须是：

- 最近 5-10 章最容易遗忘的信息
- 下一次开写最可能马上用到的关系、限制、钩子
- 短期窗口内最该反复回看的硬事实

写入 `notes/hook_debts.md` 的，必须是：

- 新增伏笔 / 债务
- 债务状态变化
- 债务预计兑现区间
- 已兑现或已废弃的债务留痕
- 当前写作窗口内必须反复盯住的活跃债务

关于 `notes/hook_debts.md`，还必须额外遵守：

- 它是投影板，不是第二份 `chapter_plan.md`。
- 不要把全书所有真相、所有支线、所有终局逻辑都抄进去。
- 如果某条内容只是存在于全局章纲或暗线真相里、但还没进入当前写作窗口，不必强行写入 `hook_debts.md`。
- 如果 `hook_debts.md` 与 `chapter_plan.md`、`hidden_logic.md`、章节 `retro.md` 冲突，以这些真源为准，再修正 `hook_debts.md`。

写入 `notes/chapter_commits.md` 的，必须是：

- 当前章节提交状态
- 该章是否已完成 `review` 与 `retro`
- 该章是否已完成状态投影
- 该章新增与兑现的关键债务摘要

写入 `notes/dashboard.md` 的，必须是：

- 当前总体进度
- 当前高优先级未完成项
- 当前待兑现债务 Top 列表
- 当前最该回看的文件

写入 `notes/rag_index.md` 的，必须是：

- 新增人物、支线、世界规则或债务对应的检索入口
- 当前最常用写作任务的回读路径

### 4. 保持“真发生”和“计划中”分开

- 已正式进入章节闭环、并在 `retro.md` 里确认的事实，才能写成“已发生”。
- 还只停留在章纲里的内容，只能写成“待兑现债务”或“当前计划”，不能伪装成既成事实。

### 5. 写完后检查是否过度堆积

更新状态时必须避免：

- 把章纲原文大段抄进状态文件
- 把主观审美判断当成运行时事实
- 把已经过期的短期信息长期留在 `memory_scratchpad.md`
- 把未确认内容写成硬约束
- 忘记同步债务表、提交日志或面板，导致投影层彼此脱节

## 状态层最小字段建议

### `notes/story_state.md`
- 当前写作边界
- 当前公开局面
- 当前隐藏张力
- 当前人物运行时状态
- 当前未兑现的债务
- 当前不能违背的约束

### `notes/memory_scratchpad.md`
- 最近确认的高优先级事实
- 最近容易忘的硬约束
- 最近关系状态
- 最近待兑现的伏笔 / 债务
- 下一次开写前优先回看

### `notes/hook_debts.md`
- 债务名
- 类型
- 首次出现
- 当前状态
- 预计兑现区间
- 实际兑现章节
- 相关人物
- 兑现方式

### `notes/chapter_commits.md`
- 章节
- 当前状态
- draft / review / retro 完成情况
- 已投影文件
- 本章新增事实摘要
- 本章新增债务
- 本章兑现债务

### `notes/dashboard.md`
- 当前写作进度
- 当前技能分工
- 当前高优先级未完成项
- 当前待兑现债务 Top 列表

### `notes/rag_index.md`
- 按任务检索
- 按人物检索
- 按状态检索

## 中止条件

出现以下情况时，停止写状态，先回到上游文件：

- `retro.md` 为空或失真
- 多个章节事实互相冲突
- 章纲与运行时事实打架
- 你无法判断某条信息到底已发生还是未发生

## 输出要求

当你执行本技能后，应清楚说明：

- 更新了哪些状态文件
- 依据的是哪几章的 `retro.md` 或事实来源
- 哪些内容被写成长期状态，哪些只放进短期记忆
- 哪些债务状态、提交状态和检索入口被同步更新
- 是否还发现上游 `retro.md` 需要补充
