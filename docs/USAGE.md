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
- 生成项目级 `README.md`。
- 创建 `.trae/skills/*` 符号链接，指向当前 `kit/skills/*`。
- 生成 `.novelkit-lock.json`，记录安装版本、项目名和受管文件哈希。
- 如果提供了 `--brief`，还会把这段设想先写进 `outline/00_core/premise.md`、`outline/00_core/theme.md`、`outline/03_plot/storylines.md` 和项目 `README.md`。

`new` 和 `init-here` 的区别：

- `new`：适合你明确传一个目标路径
- `init-here`：适合你已经 `cd` 到空目录里，想让 AI 就地开书

## 3. 在项目里怎么用

完成初始化后，小说项目里会有：

- `outline/`：稳定设定层。
- `chapters/`：章节执行层。
- `notes/`：运行时状态层。
- `scripts/novelctl.py`：本地轻量 CLI。
- `.trae/skills/`：从 `kit` 接入的技能入口。

其中建议把：

- `.trae/skills/novel-router`

当成总入口。也就是说，如果你只是跟 AI 说：

- `写大纲`
- `继续这本书`
- `帮我推进一下`
- `整理这本小说`

AI 应该先让 `novel-router` 判断任务类型，再切到：

- `novel-consistency`
- `novel-write`
- `novel-de-ai`
- `novel-state`

推荐顺序：

1. 先补 `outline/00_core` 与 `outline/03_plot/chapter_plan.md`
2. 如果你的说法比较笼统，先经过 `novel-router`
3. 再补人物、关系、地图、暗线
4. 再按章节模板往下写
5. 每章写完后执行：

```bash
python3 scripts/novelctl.py refresh
```

如果某章已经闭环完整，也可以：

```bash
python3 scripts/novelctl.py project ch_001
```

## 4. 怎么检查项目是不是落后了

```bash
python3 /path/to/novel-kit/tools/novelkit.py check /absolute/path/to/project
python3 /path/to/novel-kit/tools/novelkit.py check-here
```

这个命令会告诉你：

- 项目当前安装的是哪个 `kit` 版本
- 当前 `kit` 已经升级到了哪个版本
- 哪些 skills 链接正常
- 哪些骨架文件是干净的
- 哪些骨架文件被你本地改过，因此升级时会被跳过

## 5. 怎么升级项目

```bash
python3 /path/to/novel-kit/tools/novelkit.py upgrade /absolute/path/to/project
python3 /path/to/novel-kit/tools/novelkit.py sync-here
```

默认规则：

- 没改过的文件：自动升级
- 改过的文件：默认跳过
- 缺失的文件：自动补回
- skills 链接异常：自动修复
- `README / premise / theme / storylines` 这几个起手文件默认视为用户主文件，`sync-here` 不会主动覆盖

`upgrade` 和 `sync-here` 的区别：

- `upgrade`：你指定某个项目路径
- `sync-here`：你站在项目根目录里，直接修当前项目

如果你就是想把模板重置成 `kit` 最新版：

```bash
python3 /path/to/novel-kit/tools/novelkit.py upgrade /absolute/path/to/project --force
python3 /path/to/novel-kit/tools/novelkit.py sync-here --force
```

## 6. 什么时候该改 kit，什么时候只改项目

改 `kit`：

- 通用 SOP 变了
- 章节模板更好了
- 状态层约定更稳了
- CLI 通用能力增强了

只改项目：

- 某本书独有的人设和朝局
- 某本书特定的章纲结构
- 某本书临时需要的实验目录
- 某本书特殊风格样例
