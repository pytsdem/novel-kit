# Usage

## 1. 最贴近 AI 的说法

你以后可以直接在空文件夹里对 AI 说：

- `用这个 kit 帮我新建一个小说框架：女主女扮男装做知县，青梅成了寡妇，还带着太子私生子`

AI 真正执行时，推荐落到下面这个命令：

```bash
python3 /path/to/novel-kit/tools/novelkit.py init-here --name "项目名" --brief "你的小说设想"
```

如果你是在已有项目里补依赖、补 skills、补缺的模板文件，对 AI 说：

- `帮我更新依赖，把 skill 和缺的骨架补上`

AI 真正执行时，推荐落到：

```bash
python3 /path/to/novel-kit/tools/novelkit.py sync-here
```

## 2. 初始化新小说项目

```bash
python3 tools/novelkit.py new /absolute/path/to/project --name "书名"
python3 tools/novelkit.py init-here --name "书名" --brief "一句话设想"
```

执行后会发生这些事：

- 把 `skeleton/` 复制到目标目录。
- 放入 `KIT_CAPABILITIES.md`，作为当前项目的能力边界说明书。
- 生成项目级 `项目说明.md`。
- 生成 `novel-bootstrap.md` 与 `资料索引.md` 两个起手文件。
- 生成中文命名的大纲文件、状态文件和章节模板文件。
- 创建 `.trae/skills/*` 符号链接，指向当前 `kit/skills/*`。
- 生成 `.novelkit-lock.json`，记录安装版本、项目名和受管文件哈希。
- 如果提供了 `--brief`，还会把这段设想先写进 `outline/00_core/故事前提.md`、`outline/00_core/主题.md`、`outline/03_plot/故事线.md`、`novel-bootstrap.md` 和项目 `项目说明.md`。

初始化完成后，建议先看：

- `KIT_CAPABILITIES.md`：确认当前 kit 的能力边界，以及默认的讨论 / 规划 / 执行 / 复审模式。
- `novel-bootstrap.md`：开始第一轮开书访谈与真源补全。
- `资料索引.md`：记录题材资料、术语、参考作品与待查问题。

`new` 和 `init-here` 的区别：

- `new`：适合你明确传一个目标路径。
- `init-here`：适合你已经 `cd` 到空目录里，想让 AI 就地开书。

## 3. 动态骨架怎么用

这是动态骨架，不是固定表单。只补这本书真正需要的文件；不适用的部分可以留空、跳过，或在自定义模块里另开专题。

请优先记住这几条：

- 不要因为目录里有文件，就默认它必须填写。
- 不要为了骨架完整，一次性把所有 world 文件写满。
- 优先补当前写作立即需要的真源，而不是一次性补齐所有目录。
- `outline/01_world/` 只是默认入口，不是必填集合。
- 如果默认分类不适合当前题材，直接到 `outline/01_world/自定义模块/` 新建专题文件。

你可以把小说粗分成三类：

- `轻世界型`：剧情主要靠人物关系、情绪、悬念或局部事件推进，只需要最小背景信息。
- `中世界型`：剧情会依赖部分制度、地理、势力或专业规则，需要补关键 world 文件。
- `重世界型`：剧情强依赖时代规则、权力结构、地图、制度或题材知识，需要系统补 world 文件和自定义专题。

## 4. 在项目里怎么用

完成初始化后，小说项目里会有：

- `outline/`：稳定设定层。
- `chapters/`：章节执行层。
- `notes/`：运行时状态层。
- `novel-bootstrap.md`：AI 开书起步文档。
- `资料索引.md`：题材资料、参考作品与术语入口。
- `notes/建书状态.json`：当前建书阶段与待确认项。
- `scripts/novelctl.py`：本地轻量 CLI。
- `.trae/skills/`：从 `kit` 接入的技能入口。

推荐顺序：

1. 先补 `novel-bootstrap.md`、`资料索引.md`、`outline/00_core/故事前提.md`。
2. 再判断当前是轻世界型、中世界型还是重世界型。
3. 如果还是开书初期，优先经过 `.trae/skills/novel-bootstrap`。
4. 再补 `outline/03_plot/故事线.md`、`outline/03_plot/章节计划.md`。
5. 只在剧情真的依赖 world 规则时，再补 `地图 / 势力 / 政务机制 / 权力结构`，或去 `outline/01_world/自定义模块/` 新开专题。
6. 如果需求比较笼统，再经过 `.trae/skills/novel-router`。
7. 再按章节模板往下写。
8. 每章写完后执行：

```bash
python3 scripts/novelctl.py refresh
```

如果某章已经闭环完整，也可以：

```bash
python3 scripts/novelctl.py project ch_001
python3 scripts/novelctl.py project ch_001 --status projected
```

## 5. 怎么检查项目是不是落后了

```bash
python3 /path/to/novel-kit/tools/novelkit.py check /absolute/path/to/project
python3 /path/to/novel-kit/tools/novelkit.py check-here
```

这个命令会告诉你：

- 项目当前安装的是哪个 `kit` 版本。
- 当前 `kit` 已经升级到了哪个版本。
- 哪些 skills 链接正常。
- 哪些骨架文件是干净的。
- 哪些骨架文件被你本地改过，因此升级时会被跳过。

## 6. 怎么升级项目

```bash
python3 /path/to/novel-kit/tools/novelkit.py upgrade /absolute/path/to/project
python3 /path/to/novel-kit/tools/novelkit.py sync-here
```

默认规则：

- 没改过的文件：自动升级。
- 改过的文件：默认跳过。
- 缺失的文件：自动补回。
- skills 链接异常：自动修复。
- `项目说明 / novel-bootstrap / 资料索引 / 故事前提 / 主题 / 故事线` 这些起手文件默认视为用户主文件，`sync-here` 不会主动覆盖。
- 旧项目如果还保留英文路径，工具会尽量兼容识别，并在升级时往中文路径迁移。

`upgrade` 和 `sync-here` 的区别：

- `upgrade`：你指定某个项目路径。
- `sync-here`：你站在项目根目录里，直接修当前项目。

如果你就是想把模板重置成 `kit` 最新版：

```bash
python3 /path/to/novel-kit/tools/novelkit.py upgrade /absolute/path/to/project --force
python3 /path/to/novel-kit/tools/novelkit.py sync-here --force
```

## 7. 什么时候该改 kit，什么时候只改项目

改 `kit`：

- 通用 SOP 变了。
- 章节模板更好了。
- 状态层约定更稳了。
- CLI 通用能力增强了。
- 某种动态骨架判断已经被反复证明通用。

只改项目：

- 某本书独有的人设和朝局。
- 某本书特定的章纲结构。
- 某本书临时需要的实验目录。
- 某本书特殊风格样例。
- 某本书专属的题材专题文件。
