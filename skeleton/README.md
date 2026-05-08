# {{PROJECT_TITLE}}

一部小说的结构化创作仓库。

这个项目默认把写作拆成四层：

- `outline/`：稳定设定层
- `chapters/`：章节执行层
- `notes/`：运行时状态层
- `scripts/`：轻量工具层

## 目录结构

```text
/
├── outline/
├── chapters/
│   └── _templates/
├── notes/
├── scripts/
├── .trae/skills/
└── README.md
```

## 推荐工作流

1. 先补 `outline/00_core/premise.md`
2. 再补 `outline/03_plot/chapter_plan.md`
3. 再补人物、关系、世界规则、时间线和暗线
4. 写章前先生成 `prewrite.md` 与 `scene_cards.md`
5. 写完正文后补 `review.md` 和 `retro.md`
6. 用 `python3 scripts/novelctl.py refresh` 刷新状态层

## 常用命令

```bash
python3 scripts/novelctl.py refresh
python3 scripts/novelctl.py project ch_001
python3 scripts/novelctl.py project ch_001 --status projected
```

## 技能入口

- `.trae/skills/novel-consistency`
- `.trae/skills/novel-write`
- `.trae/skills/novel-de-ai`
- `.trae/skills/novel-state`

这些 skills 来自 `novel-kit`，如果你更新了 `kit`，记得回到项目执行一次 `check` 或 `upgrade`。
