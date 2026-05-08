# 章节流程模板

最小闭环只保留五件套：`prewrite -> scene_cards -> draft -> review -> retro`。

## 文件说明
- `chapter_prewrite.md`：写前任务书，决定这一章写什么、不写什么。
- `scene_card.md`：本章场景拆分模板，不是正文，只做场面设计。
- `chapter_review.md`：写后检查模板，用来找连贯性、张力和信息投放问题，并强制检查强钩子、强信息、强冲突、强情绪，以及角色在场、功能和退场是否清楚。
- `chapter_review.md`：写后检查模板，用来找连贯性、张力和信息投放问题，并强制检查强钩子、强信息、强冲突、强情绪、最低理解信息、关键台词承重，以及角色在场、退场和未出场人物承重是否清楚。
- `chapter_retro.md`：写后事实沉淀模板，服务下一章。

## 推荐顺序
1. 先复制 `chapter_prewrite.md` 到章节目录，填清这一章的目标和边界。
2. 再用 `scene_card.md` 拆本章场景，确认每场戏做什么。
3. `draft.md` 只放正文。
4. 写完后用 `chapter_review.md` 做硬检查，尤其确认本章是否真的交付了强钩子、强信息、强冲突、强情绪，以及关键台词是不是靠得住、未出场人物有没有被硬拿来承重。
5. 最后用 `chapter_retro.md` 沉淀事实、关系变化和约束；这一步默认由 `novel-write` 先生成初稿，再由用户确认。

## 改已有正文时怎么走
- 不要默认把五件套全部重做一遍。
- 只改 prose、语气、局部张力：优先只改 `draft.md`。
- 改某一场戏怎么发生、怎么收尾：改 `scene_cards.md`，再改 `draft.md`。
- 改本章核心目的、必须发生、禁止泄露或结尾钩子：先改 `prewrite.md`，再同步 `scene_cards.md` 和 `draft.md`。
- 如果改动没有改变本章事实、伏笔状态和后续约束，`retro.md` 可以不重写。
- 如果改动没有改变结构，只是正文更顺了，`review.md` 可以只补修订说明，不必整份重做。

## 正式写正文前的必读清单
1. 先读 `outline/03_plot/chapter_plan.md` 对应章纲，确认这一章在全书里负责什么。
2. 再读本章 `prewrite.md`，把“必须发生 / 禁止泄露 / 人物状态边界 / 结尾钩子”当成硬约束。
3. 补读直接相关设定文件，通常至少包括：
- `outline/02_characters/characters.md`
- `outline/02_characters/relationship_map.md`
- `outline/01_world/map.md`
- `outline/03_plot/timeline.md`
4. 如果本章涉及朝局、转运、军需、门阀、旧案或隐藏真相，再补读：
- `outline/01_world/political_mechanics.md`
- `outline/04_secrets/hidden_logic.md`
- `outline/01_world/factions.md`
- `outline/01_world/state_structure.md`
5. 把本章正文先拆进 `scene_cards.md`，每场只写清地点、人物、必须发生、关系推进、信息新增、收尾钩子。
6. 正文写作时按场景块推进，不要一口气凭感觉写到底。
7. 每写完一个场景，立刻回看一次：有没有越界泄露、有没有人物失真、有没有重复上一场冲突。
8. 初稿完成后，必须用 `review.md` 逐项检查，再把已发生事实沉进 `retro.md`。

## CLI 闭环
- 现在仓库提供了轻量 CLI：`python3 scripts/novelctl.py`
- `python3 scripts/novelctl.py refresh`
  - 重建 `chapter_commits.md`
  - 刷新 `dashboard.md`
  - 刷新 `rag_index.md`
  - 刷新 `story_state.md`、`memory_scratchpad.md`、`hook_debts.md` 里的自动投影块
- `python3 scripts/novelctl.py project ch_001`
  - 尝试把指定章节推进到更高状态
  - 如果 `draft + review + retro` 都已有实质内容，会自动投到 `projected`
  - 如果条件还不够，也会刷新状态文件，但不会强行提升状态
- `python3 scripts/novelctl.py project ch_001 --status projected`
  - 显式要求投到 `projected`
  - 只有该章 `draft / review / retro` 都有实质内容时才会成功

## retro 写法建议
- `retro.md` 不是自动从正文里无脑抽摘要，而是“本章哪些东西算正式发生”的确认层。
- 正常流程里，应由 `novel-write` 基于当前 `draft.md + review.md` 先生成 `retro.md` 初稿，再由用户确认。
- 用户通常只需要修正误判、补漏，不需要从空白手写整份 `retro.md`。
- `retro.md` 里的关键项目尽量用项目符号写清，CLI 才能稳定识别。
- `伏笔新增` 和 `伏笔兑现` 建议使用 `字段=值` 格式，便于自动同步到债务追踪表和投影摘要。

## 长章节防遗忘规则
- 长章节不要直接按字数推进，要按场景推进。
- 每个场景都要回答六件事：`在哪 / 谁在场 / 发生什么 / 推进什么关系 / 新增什么信息 / 以什么钩子收尾`。
- 如果中途发现人物状态、走位、已知信息开始模糊，先停下来回看 `prewrite.md`、`scene_cards.md` 和相关设定，不要硬写。
- 正文里只放正文；所有判断、约束、补充资料都外置到章节配套文件。

## prewrite 生成 SOP
1. 先在 `outline/03_plot/chapter_plan.md` 找到对应章号，抽出三件事：`本章主事件 / 本章关系推进 / 本章章尾钩子`。
2. 再读本章直接相关的人物与关系设定，至少包括：
- `outline/02_characters/characters.md`
- `outline/02_characters/relationship_map.md`
3. 再读本章场景会用到的现实约束，至少包括：
- `outline/01_world/map.md`
- `outline/03_plot/timeline.md`
4. 如果这一章涉及朝局、旧案、军需、转运、门阀或隐藏真相，再补读：
- `outline/01_world/political_mechanics.md`
- `outline/01_world/factions.md`
- `outline/01_world/state_structure.md`
- `outline/04_secrets/hidden_logic.md`
5. 把以上信息压缩成 `prewrite.md` 的七栏：
- `本章核心目的`：这章在全书里负责什么。
- `本章必须发生`：没有这些事，这章就不成立。
- `本章禁止泄露`：现在还不能说破什么。
- `本章人物状态边界`：谁此刻能做到哪一步，不能做到哪一步。
- `本章情绪转折`：这一章情绪怎样变化，不能重复打转。
- `本章结尾钩子`：这一章最后必须把读者推向哪里。
- `需要检索的资料`：正式写正文前还要补看的文件或设定。
6. 生成 `prewrite` 时，每一条都必须能回指来源，不允许纯靠感觉填写。
7. 如果发现同一章需要依赖太多设定，先在 `prewrite.md` 里压缩，再去写 `scene_cards.md`，不要边翻资料边直接写正文。
