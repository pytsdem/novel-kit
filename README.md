# novel-kit

一个可复用的“小说骨架 + 写作技能 + 初始化工具”仓库。

它把三类东西拆开管理：

- `skills/`：通用写作技能真源，供所有小说项目复用。
- `skeleton/`：新项目的默认起点骨架，包括大纲目录、章节模板、状态层和轻量脚本。
- `tools/novelkit.py`：初始化与升级工具，负责把 `kit` 安装进具体小说项目。

## 适合解决什么问题

- 新开一本小说时，不想再从零搭目录、模板、状态文件和技能。
- 写作过程中持续优化了 skills，希望其他小说项目也能同步获得更新。
- 想把“通用方法论”和“具体小说内容”拆开，避免每次开新书都复制一堆旧设定。

## 仓库结构

```text
novel-kit/
├── KIT_CAPABILITIES.md
├── skills/
│   ├── novel-bootstrap/
│   ├── novel-router/
│   ├── novel-consistency/
│   ├── novel-write/
│   ├── novel-de-ai/
│   └── novel-state/
├── skeleton/
│   ├── 项目说明.md
│   ├── novel-bootstrap.md
│   ├── 资料索引.md
│   ├── outline/
│   │   └── 01_world/
│   │       └── 自定义模块/
│   ├── chapters/_templates/
│   ├── notes/
│   ├── scripts/
│   └── KIT_CAPABILITIES.md
├── docs/
│   ├── USAGE.md
│   └── UPGRADE_MODEL.md
├── tools/
│   └── novelkit.py
├── manifest.json
└── VERSION
```

- `KIT_CAPABILITIES.md`：当前 kit 的能力边界、自我说明书，以及默认工作模式规则。

## 设计原则

- `kit` 只保留共性，不携带某一本书的具体剧情和人设。
- `skills` 在项目里以符号链接接入，更新 `kit` 后所有项目都能一起受益。
- `skeleton` 在新项目里以普通文件复制，允许项目内继续自由演化。
- 这是动态骨架，不是固定表单。只补这本书真正需要的文件；不适用的部分可以留空、跳过，或在自定义模块里另开专题。
- `outline/01_world/` 只是默认入口，不要求每本书都把世界观五件套写满。
- world 文件是否需要填写，取决于这本书是否真的依赖这些规则推进剧情；优先补当前写作立即需要的真源。
- `upgrade` 默认只覆盖“项目里没改过”的文件；改过的文件会跳过并提示人工处理。
- `项目说明 / novel-bootstrap / 资料索引 / 故事前提 / 主题 / 故事线` 这些起手就会改的核心文件，默认按用户文件对待，`sync-here` 不会主动覆盖。
- 小说正文、个人设定、运行中的章节内容，永远不由 `kit` 自动覆盖。

## 最简单用法

你以后几乎可以只记两句话，对 AI 说就行。

1. 在一个空文件夹里说：
   `用这个 kit 帮我新建一个小说框架：这里写你的小说设想`
2. 在一个已经接入过 `kit` 的项目里说：
   `帮我更新依赖，把 skill 和缺的骨架补上`

如果 AI 需要落到命令，对应的就是：

```bash
python3 /path/to/novel-kit/tools/novelkit.py init-here --name "书名" --brief "这里写小说设想"
python3 /path/to/novel-kit/tools/novelkit.py sync-here
```

## 核心命令

```bash
python3 tools/novelkit.py new /absolute/path/to/project --name "书名"
python3 tools/novelkit.py init-here --name "书名" --brief "一句话设想"
python3 tools/novelkit.py check /absolute/path/to/project
python3 tools/novelkit.py check-here
python3 tools/novelkit.py upgrade /absolute/path/to/project
python3 tools/novelkit.py sync-here
python3 tools/novelkit.py upgrade /absolute/path/to/project --force
```

- `new`：创建一个全新的小说项目骨架，并把 `.trae/skills` 链到当前 `kit`。
- `init-here`：直接把“当前目录”初始化成小说项目，适合你先建一个空文件夹，再让 AI 一句话开书。
- `check`：检查项目当前安装的 `kit` 版本、skills 链接状态，以及哪些受管文件已经被本地修改。
- `check-here`：检查当前目录下这个项目的状态。
- `upgrade`：把 `kit` 的最新骨架安全同步到项目；默认跳过本地已改文件。
- `sync-here`：修复当前目录下项目的 skill 链接，并补回缺失的骨架文件。
- `upgrade --force`：强制覆盖受管文件，仅在你明确知道自己要重置模板时使用。

## 新项目会得到什么

- 一个按 `outline / chapters / notes / scripts` 分层的项目骨架。
- 三个起手文件：`项目说明.md`、`novel-bootstrap.md`、`资料索引.md`。
- 一个开书访谈 skill：`novel-bootstrap`。
- 一个总入口路由 skill：`novel-router`。
- 一套章节闭环模板：`写前任务书 -> 场景卡 -> 正文 -> 审稿 -> 复盘`。
- 一套可复用的小说写作 skills。
- 一个轻量 CLI：`scripts/novelctl.py`。
- 一个锁文件：`.novelkit-lock.json`，用于记录当前项目安装的 `kit` 版本和文件哈希。
- 如果你提供了 `--brief`，还会自动把这段设想先写进 `故事前提 / 主题 / 故事线 / novel-bootstrap / 项目说明`。

## 动态骨架怎么理解

- 这套骨架是默认起点，不是必填清单。
- 用户不需要按目录把所有文件都写满。
- 尤其 `outline/01_world/` 只提供默认入口，不要求每本书都写完 `世界观 / 地图 / 势力 / 政务机制 / 权力结构`。
- 如果当前题材只需要最小背景信息，可以只补 `故事前提`、`主题`、`故事线`、`章节计划` 和少量人物关系。
- 如果默认 world 分类不适合当前小说，就去 `outline/01_world/自定义模块/` 新建专题文件，不要强行塞进通用 world 文件。

## 推荐工作流

1. 先看 `KIT_CAPABILITIES.md`，确认当前 kit 的能力边界和工作模式。
2. 再看 `novel-bootstrap.md`，判断这轮是讨论、规划还是执行。
3. 先补当前写作立即需要的真源，通常从 `故事前提 / 主题 / 故事线 / 章节计划` 开始。
4. 如果这本书是轻世界型，不要为了骨架完整去强填 world 文件。
5. 如果这本书是中世界型或重世界型，再补 `地图 / 势力 / 制度 / 权力结构`，或在 `outline/01_world/自定义模块/` 新开专题。
6. 如果你的说法比较笼统，例如“写大纲 / 继续这本书 / 帮我推进一下”，先经过 `.trae/skills/novel-router`。
7. 开始写某章时，用 `.trae/skills/novel-write` 按章节闭环推进。
8. 章节确认后，用 `.trae/skills/novel-state` 或 `scripts/novelctl.py` 刷新状态层。

## 如何更新这个 kit

当你发现以下内容值得沉淀成共性能力时，改这个仓库：

- 通用技能规则
- 章节模板
- 目录骨架
- 状态层约定
- 通用脚本
- README 和方法文档

如果某条规则只适用于某一本书，先留在具体项目里，不要急着回收到 `kit`。

## 文档入口

- 详细使用方式见 `docs/USAGE.md`
- 升级策略见 `docs/UPGRADE_MODEL.md`
- 能力边界说明见 `KIT_CAPABILITIES.md`
