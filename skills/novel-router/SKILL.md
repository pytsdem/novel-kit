---
name: "novel-router"
description: "Routes broad novel-work requests to the right skill. Invoke when the user says things like write outline, continue the novel, update setup, polish prose, or sync state."
---

# Novel Router

用于小说项目的总入口路由技能。

它不负责直接产出最终大纲或正文，而是先判断用户当前到底在做哪一类工作，再把任务切到最合适的已有技能：

- `novel-consistency`
- `novel-write`
- `novel-de-ai`
- `novel-state`

## 何时触发

出现以下任一情况时，优先先过一遍本技能：

- 用户说法比较笼统，例如：
  - “写大纲”
  - “继续这本小说”
  - “帮我推进一下”
  - “整理这本书”
  - “看看现在该怎么写”
  - “把这个小说框架搭起来”
- 用户给了一段小说设想，但没有明确说是要先做设定、章纲还是正文。
- 用户的请求同时可能牵动多层，例如既像改设定，又像准备写正文。
- 你不确定应先调用 `novel-consistency` 还是 `novel-write`。

## 不必触发

以下情况不需要先经过本技能，直接去对应技能即可：

- 用户明确说“写第 X 章正文” -> `novel-write`
- 用户明确说“改 chapter_plan / 改设定 / 改人物卡” -> `novel-consistency`
- 用户明确说“去 AI 味 / 润自然一点” -> `novel-de-ai`
- 用户明确说“同步状态 / 更新债务 / 刷新最近事实” -> `novel-state`

## 核心任务

你要先回答一件事：

- 用户这次要的，到底是 `策划`、`执行`、`润稿`，还是 `状态同步`？

然后再分发。

## 路由规则

### 1. 设定 / 大纲 / 章纲 / 世界观 / 人设

如果用户主要在做：

- 写大纲
- 改大纲
- 整理设定
- 补人物关系
- 改时间线
- 改朝局 / 阵营 / 世界规则
- 调 `chapter_plan`

优先切到：

- `novel-consistency`

典型触发词：

- “写大纲”
- “搭框架”
- “补设定”
- “理一下人物”
- “看 chapter_plan 顺不顺”

### 2. 章节执行 / 正文 / 五件套

如果用户主要在做：

- 写某一章
- 续写
- 重写某章
- 生成 `prewrite / scene_cards / draft / review / retro`
- 按流程推进一章

优先切到：

- `novel-write`

典型触发词：

- “写第 1 章”
- “按流程写这一章”
- “出个 prewrite”
- “继续正文”

### 3. 去 AI 味 / 润稿 / 压解释感

如果用户主要在做：

- 去 AI 味
- 润得自然一点
- 压解释感
- 改 prose 质感

优先切到：

- `novel-de-ai`

典型触发词：

- “这段太 AI 了”
- “润一下”
- “压一压解释感”
- “写得更像人一点”

### 4. 运行时状态 / 债务 / 记忆 / 面板

如果用户主要在做：

- 同步状态
- 更新最近事实
- 刷新债务表
- 看现在故事进行到哪
- 刷新 dashboard / rag_index / chapter_commits

优先切到：

- `novel-state`

典型触发词：

- “同步状态”
- “更新债务”
- “刷新一下”
- “看现在写到哪了”

## 冲突时怎么判

如果一句话同时像两类任务，按下面顺序决策：

1. 先看用户是不是要“改全局逻辑”  
   - 是 -> `novel-consistency`
2. 否则看用户是不是要“直接写某章”  
   - 是 -> `novel-write`
3. 否则看用户是不是只改 prose 质感  
   - 是 -> `novel-de-ai`
4. 否则看用户是不是只做状态同步  
   - 是 -> `novel-state`

如果仍然不确定，默认先去：

- `novel-consistency`

因为先把方向判清，通常比直接写错层更安全。

## 初始化项目时的默认理解

如果用户刚用 `novel-kit` 初始化了新项目，然后说：

- “帮我写大纲”
- “先把这本书框架搭出来”
- “根据这个设想开做”

默认先切到：

- `novel-consistency`

因为这时最优先的通常是把：

- `premise`
- `theme`
- `storylines`
- `characters`
- `chapter_plan`

这些真源先建起来，而不是立刻写正文。

## 输出要求

当你经过本技能后，至少要明确说明：

- 你把这次请求判断成哪一类任务
- 你接下来准备调用哪个技能
- 为什么不是另外几个技能

不要只说“开始处理”，而不告诉用户你把它分流到了哪里。

## 反例

不要出现以下情况：

- 用户说“写大纲”，你直接去写 `draft.md`
- 用户说“去 AI 味”，你先改人物设定
- 用户说“同步状态”，你却去重写章纲
- 用户说“继续这本小说”，你不做判断就直接产出正文
