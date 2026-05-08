# Usage

## 1. 初始化新小说项目

```bash
python3 tools/novelkit.py new /absolute/path/to/project --name "书名"
```

执行后会发生这些事：

- 把 `skeleton/` 复制到目标目录。
- 生成项目级 `README.md`。
- 创建 `.trae/skills/*` 符号链接，指向当前 `kit/skills/*`。
- 生成 `.novelkit-lock.json`，记录安装版本、项目名和受管文件哈希。

## 2. 在项目里怎么用

完成初始化后，小说项目里会有：

- `outline/`：稳定设定层。
- `chapters/`：章节执行层。
- `notes/`：运行时状态层。
- `scripts/novelctl.py`：本地轻量 CLI。
- `.trae/skills/`：从 `kit` 接入的技能入口。

推荐顺序：

1. 先补 `outline/00_core` 与 `outline/03_plot/chapter_plan.md`
2. 再补人物、关系、地图、暗线
3. 再按章节模板往下写
4. 每章写完后执行：

```bash
python3 scripts/novelctl.py refresh
```

如果某章已经闭环完整，也可以：

```bash
python3 scripts/novelctl.py project ch_001
```

## 3. 怎么检查项目是不是落后了

```bash
python3 /path/to/novel-kit/tools/novelkit.py check /absolute/path/to/project
```

这个命令会告诉你：

- 项目当前安装的是哪个 `kit` 版本
- 当前 `kit` 已经升级到了哪个版本
- 哪些 skills 链接正常
- 哪些骨架文件是干净的
- 哪些骨架文件被你本地改过，因此升级时会被跳过

## 4. 怎么升级项目

```bash
python3 /path/to/novel-kit/tools/novelkit.py upgrade /absolute/path/to/project
```

默认规则：

- 没改过的文件：自动升级
- 改过的文件：默认跳过
- 缺失的文件：自动补回
- skills 链接异常：自动修复

如果你就是想把模板重置成 `kit` 最新版：

```bash
python3 /path/to/novel-kit/tools/novelkit.py upgrade /absolute/path/to/project --force
```

## 5. 什么时候该改 kit，什么时候只改项目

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
