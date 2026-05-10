#!/usr/bin/env python3
from __future__ import annotations

import argparse
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Tuple


ROOT = Path(__file__).resolve().parents[1]
NOTES_DIR = ROOT / "notes"
CHAPTERS_DIR = ROOT / "chapters"
OUTLINE_DIR = ROOT / "outline"

LEGACY_CHAPTER_FILES = {
    "写前任务书.md": "prewrite.md",
    "场景卡.md": "scene_cards.md",
    "正文.md": "draft.md",
    "审稿.md": "review.md",
    "复盘.md": "retro.md",
}
LEGACY_NOTES_FILES = {
    "章节提交日志.md": "chapter_commits.md",
    "写作面板.md": "dashboard.md",
    "检索索引.md": "rag_index.md",
    "故事状态.md": "story_state.md",
    "短期记忆.md": "memory_scratchpad.md",
    "伏笔债务表.md": "hook_debts.md",
}
LEGACY_OUTLINE_FILES = {
    ("03_plot", "章节计划.md"): "chapter_plan.md",
    ("02_characters", "人物卡.md"): "characters.md",
    ("02_characters", "关系图.md"): "relationship_map.md",
    ("03_plot", "支线.md"): "secondary_arcs.md",
    ("00_core", "故事前提.md"): "premise.md",
}


def prefer_existing(base: Path, preferred: str, legacy: str | None = None) -> Path:
    preferred_path = base / preferred
    if preferred_path.exists():
        return preferred_path
    if legacy:
        legacy_path = base / legacy
        if legacy_path.exists():
            return legacy_path
    return preferred_path


def outline_file(*parts: str) -> Path:
    directory = OUTLINE_DIR.joinpath(*parts[:-1])
    preferred = parts[-1]
    legacy = LEGACY_OUTLINE_FILES.get((str(Path(*parts[:-1])), preferred))
    return prefer_existing(directory, preferred, legacy)


def chapter_file(chapter_dir: Path, preferred: str) -> Path:
    return prefer_existing(chapter_dir, preferred, LEGACY_CHAPTER_FILES.get(preferred))


PREWRITE_FILE = "写前任务书.md"
SCENE_CARDS_FILE = "场景卡.md"
DRAFT_FILE = "正文.md"
REVIEW_FILE = "审稿.md"
RETRO_FILE = "复盘.md"

COMMIT_FILE = prefer_existing(NOTES_DIR, "章节提交日志.md", LEGACY_NOTES_FILES["章节提交日志.md"])
DASHBOARD_FILE = prefer_existing(NOTES_DIR, "写作面板.md", LEGACY_NOTES_FILES["写作面板.md"])
RAG_INDEX_FILE = prefer_existing(NOTES_DIR, "检索索引.md", LEGACY_NOTES_FILES["检索索引.md"])
STORY_STATE_FILE = prefer_existing(NOTES_DIR, "故事状态.md", LEGACY_NOTES_FILES["故事状态.md"])
MEMORY_FILE = prefer_existing(NOTES_DIR, "短期记忆.md", LEGACY_NOTES_FILES["短期记忆.md"])
HOOK_DEBTS_FILE = prefer_existing(NOTES_DIR, "伏笔债务表.md", LEGACY_NOTES_FILES["伏笔债务表.md"])

CHAPTER_PLAN_FILE = outline_file("03_plot", "章节计划.md")
CHARACTERS_FILE = outline_file("02_characters", "人物卡.md")
RELATIONSHIP_FILE = outline_file("02_characters", "关系图.md")
SECONDARY_ARCS_FILE = outline_file("03_plot", "支线.md")
PREMISE_FILE = outline_file("00_core", "故事前提.md")

STATUS_ORDER = {
    "drafted": 1,
    "reviewed": 2,
    "accepted": 3,
    "projected": 4,
}
PROJECTED_FILES = [
    "故事状态.md",
    "短期记忆.md",
    "伏笔债务表.md",
    "章节提交日志.md",
    "写作面板.md",
    "检索索引.md",
]
DEBT_STATE_PRIORITY = {
    "已埋下": 1,
    "待推进": 2,
    "待兑现": 3,
    "已兑现": 4,
    "已废弃": 5,
}


@dataclass
class ChapterInfo:
    chapter: str
    draft_done: bool
    review_done: bool
    retro_done: bool
    detected_status: str
    final_status: str
    facts: List[str]
    state_changes: List[str]
    relationship_changes: List[str]
    debt_additions: List[dict]
    debt_resolutions: List[dict]
    unresolved: List[str]
    constraints: List[str]
    next_steps: List[str]


def read_text(path: Path) -> str:
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8")


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.rstrip() + "\n", encoding="utf-8")


def meaningful_lines(text: str) -> List[str]:
    lines: List[str] = []
    in_code_block = False
    for raw in text.splitlines():
        line = raw.strip()
        if line.startswith("```"):
            in_code_block = not in_code_block
            continue
        if in_code_block or not line:
            continue
        if line.startswith("<!--") and line.endswith("-->"):
            continue
        if re.match(r"^#{1,6}\s", line):
            continue
        if line in {"-", "*"}:
            continue
        lines.append(line)
    return lines


def has_meaningful_content(path: Path) -> bool:
    return bool(meaningful_lines(read_text(path)))


def parse_sections(text: str) -> Dict[str, List[str]]:
    sections: Dict[str, List[str]] = {}
    current = None
    for raw in text.splitlines():
        header_match = re.match(r"^##\s+(.*)$", raw.strip())
        if header_match:
            current = header_match.group(1).strip()
            sections[current] = []
            continue
        if current is not None:
            sections[current].append(raw.rstrip())
    return sections


def extract_bullets(lines: List[str]) -> List[str]:
    bullets = []
    for raw in lines:
        stripped = raw.strip()
        if stripped.startswith("- "):
            bullets.append(stripped[2:].strip())
    return bullets


def retro_has_projectable_content(sections: Dict[str, List[str]]) -> bool:
    tracked = [
        "本章已经发生的事实",
        "人物状态变化",
        "关系变化",
        "伏笔新增",
        "伏笔兑现",
        "尚未解决的问题",
        "后续不能违背的约束",
        "下一章建议",
    ]
    for key in tracked:
        if extract_bullets(sections.get(key, [])):
            return True
    return False


def parse_debt_bullet(item: str, default_state: str) -> dict:
    parts = [part.strip() for part in item.split("|")]
    payload = {
        "name": parts[0],
        "type": "未分类",
        "state": default_state,
        "window": "",
        "actual": "",
        "people": "",
        "method": "",
        "note": "",
    }
    key_map = {
        "类型": "type",
        "状态": "state",
        "区间": "window",
        "预计": "window",
        "实际": "actual",
        "人物": "people",
        "方式": "method",
        "备注": "note",
        "章节": "actual",
    }
    for part in parts[1:]:
        if "=" not in part:
            continue
        key, value = [segment.strip() for segment in part.split("=", 1)]
        mapped = key_map.get(key)
        if mapped:
            payload[mapped] = value
    return payload


def detect_base_status(draft_done: bool, review_done: bool, retro_done: bool) -> str:
    if draft_done and review_done and retro_done:
        return "accepted"
    if draft_done and review_done:
        return "reviewed"
    return "drafted"


def parse_commit_rows(text: str) -> Dict[str, dict]:
    rows: Dict[str, dict] = {}
    for raw in text.splitlines():
        stripped = raw.strip()
        if not stripped.startswith("| `ch_"):
            continue
        parts = [part.strip() for part in stripped.strip("|").split("|")]
        if len(parts) < 10:
            continue
        chapter = parts[0].strip("`")
        rows[chapter] = {
            "status": parts[1],
            "draft": parts[2],
            "review": parts[3],
            "retro": parts[4],
            "projected_files": parts[5],
            "facts": parts[6],
            "new_debts": parts[7],
            "resolved_debts": parts[8],
            "note": parts[9],
        }
    return rows


def upsert_managed_block(path: Path, block_name: str, title: str, body: str) -> None:
    start = f"<!-- AUTOGEN:{block_name}:START -->"
    end = f"<!-- AUTOGEN:{block_name}:END -->"
    replacement = f"{start}\n## {title}\n{body.strip()}\n{end}"
    text = read_text(path).rstrip()
    pattern = re.compile(
        rf"{re.escape(start)}.*?{re.escape(end)}",
        re.DOTALL,
    )
    if pattern.search(text):
        text = pattern.sub(replacement, text)
    else:
        if text:
            text = f"{text}\n\n{replacement}"
        else:
            text = replacement
    write_text(path, text)


def collect_chapter_info(
    chapter_dir: Path,
    existing_rows: Dict[str, dict],
    overrides: Dict[str, str],
) -> ChapterInfo:
    chapter = chapter_dir.name
    draft_done = has_meaningful_content(chapter_file(chapter_dir, DRAFT_FILE))
    review_done = has_meaningful_content(chapter_file(chapter_dir, REVIEW_FILE))
    retro_sections = parse_sections(read_text(chapter_file(chapter_dir, RETRO_FILE)))
    retro_done = retro_has_projectable_content(retro_sections)
    detected_status = detect_base_status(draft_done, review_done, retro_done)

    final_status = detected_status
    existing_status = existing_rows.get(chapter, {}).get("status")
    if existing_status in {"accepted", "projected"} and STATUS_ORDER[detected_status] >= STATUS_ORDER["accepted"]:
        final_status = existing_status
    if chapter in overrides:
        forced = overrides[chapter]
        if forced == "projected" and STATUS_ORDER[detected_status] < STATUS_ORDER["accepted"]:
            raise SystemExit(f"{chapter} 还不满足 projected 条件：需要 `正文.md`、`审稿.md`、`复盘.md` 都有实质内容。")
        if forced == "accepted" and STATUS_ORDER[detected_status] < STATUS_ORDER["accepted"]:
            raise SystemExit(f"{chapter} 还不满足 accepted 条件：需要 `正文.md`、`审稿.md`、`复盘.md` 都有实质内容。")
        if forced == "reviewed" and STATUS_ORDER[detected_status] < STATUS_ORDER["reviewed"]:
            raise SystemExit(f"{chapter} 还不满足 reviewed 条件：需要 `正文.md` 与 `审稿.md` 都有实质内容。")
        final_status = forced

    facts = extract_bullets(retro_sections.get("本章已经发生的事实", []))
    state_changes = extract_bullets(retro_sections.get("人物状态变化", []))
    relationship_changes = extract_bullets(retro_sections.get("关系变化", []))
    unresolved = extract_bullets(retro_sections.get("尚未解决的问题", []))
    constraints = extract_bullets(retro_sections.get("后续不能违背的约束", []))
    next_steps = extract_bullets(retro_sections.get("下一章建议", []))
    debt_additions = [
        parse_debt_bullet(item, "已埋下")
        for item in extract_bullets(retro_sections.get("伏笔新增", []))
    ]
    debt_resolutions = [
        parse_debt_bullet(item, "已兑现")
        for item in extract_bullets(retro_sections.get("伏笔兑现", []))
    ]

    return ChapterInfo(
        chapter=chapter,
        draft_done=draft_done,
        review_done=review_done,
        retro_done=retro_done,
        detected_status=detected_status,
        final_status=final_status,
        facts=facts,
        state_changes=state_changes,
        relationship_changes=relationship_changes,
        debt_additions=debt_additions,
        debt_resolutions=debt_resolutions,
        unresolved=unresolved,
        constraints=constraints,
        next_steps=next_steps,
    )


def chapter_sort_key(chapter_name: str) -> int:
    match = re.search(r"(\d+)$", chapter_name)
    return int(match.group(1)) if match else 999999


def collect_all_chapters(overrides: Dict[str, str] | None = None) -> List[ChapterInfo]:
    overrides = overrides or {}
    existing_rows = parse_commit_rows(read_text(COMMIT_FILE))
    chapter_dirs = sorted(
        [path for path in CHAPTERS_DIR.iterdir() if path.is_dir() and path.name.startswith("ch_")],
        key=lambda item: chapter_sort_key(item.name),
    )
    return [collect_chapter_info(path, existing_rows, overrides) for path in chapter_dirs]


def summarize_list(items: List[str], fallback: str) -> str:
    if not items:
        return fallback
    return " / ".join(items[:3])


def build_commit_markdown(chapters: List[ChapterInfo]) -> str:
    lines = [
        "# 章节提交日志",
        "",
        "> 这个文件用于记录章节从“单章文件”进入“全局状态层”的正式提交动作。",
        "> 只有完成 `正文 + 审稿 + 复盘` 的章节，才应进入 `accepted` 或 `projected`。",
        "",
        "## 状态说明",
        "- `drafted`：已开始正文，但未完成审稿。",
        "- `reviewed`：已完成 `审稿.md`，但仍可能需要改。",
        "- `accepted`：本章作为当前可继续连写版本被接受。",
        "- `projected`：本章事实已同步进 `故事状态.md`、`短期记忆.md`、`伏笔债务表.md` 等投影文件。",
        "",
        "## 当前提交表",
        "",
        "| 章节 | 当前状态 | 正文 | 审稿 | 复盘 | 已投影文件 | 本章新增事实摘要 | 本章新增债务 | 本章兑现债务 | 备注 |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for info in chapters:
        projected_files = ", ".join(PROJECTED_FILES) if info.final_status == "projected" else "无"
        fact_summary = summarize_list(
            info.facts,
            "章节闭环文件已建，待用正式正文与复盘填实",
        )
        new_debts = summarize_list(
            [item["name"] for item in info.debt_additions],
            "无",
        )
        resolved = summarize_list(
            [item["name"] for item in info.debt_resolutions],
            "无",
        )
        note_bits = []
        if not info.draft_done:
            note_bits.append("正文 待补正文")
        if info.draft_done and not info.review_done:
            note_bits.append("审稿 待补实")
        if info.review_done and not info.retro_done:
            note_bits.append("复盘 待补实")
        if info.final_status == "projected":
            note_bits.append("已完成自动投影")
        note = "；".join(note_bits) if note_bits else "状态可继续推进"
        lines.append(
            f"| `{info.chapter}` | {info.final_status} | "
            f"{'已填实' if info.draft_done else '待补'} | "
            f"{'已填实' if info.review_done else '待补'} | "
            f"{'已填实' if info.retro_done else '待补'} | "
            f"{projected_files} | {fact_summary} | {new_debts} | {resolved} | {note} |"
        )
    lines.extend(
        [
            "",
            "## 提交规则",
            "- 章节未完成 `审稿.md`，不要标成 `accepted`。",
            "- 章节未同步状态层，不能标成 `projected`。",
            "- 如果章节在 accepted 后又大改，重新执行一次 `project`，避免状态层与正文脱节。",
        ]
    )
    return "\n".join(lines)


def refresh_story_state_block(chapters: List[ChapterInfo]) -> None:
    projected = [info for info in chapters if info.final_status == "projected"]
    if not projected:
        body = "- 当前还没有进入 `projected` 的章节。"
    else:
        lines = ["- 以下内容来自已投影章节的 `复盘.md`。", ""]
        for info in projected[-5:]:
            lines.append(f"### `{info.chapter}`")
            lines.extend([f"- 已确认事实：{item}" for item in info.facts[:5]] or ["- 已确认事实：无"])
            lines.extend([f"- 人物状态变化：{item}" for item in info.state_changes[:3]])
            lines.extend([f"- 关系变化：{item}" for item in info.relationship_changes[:3]])
            lines.extend([f"- 后续约束：{item}" for item in info.constraints[:3]])
            lines.append("")
        body = "\n".join(lines).strip()
    upsert_managed_block(STORY_STATE_FILE, "PROJECTED_CHAPTERS", "自动投影记录", body)


def refresh_memory_block(chapters: List[ChapterInfo]) -> None:
    projected = [info for info in chapters if info.final_status == "projected"]
    if not projected:
        body = "- 当前还没有已投影章节，短期记忆仍以手工维护为主。"
    else:
        latest = projected[-3:]
        lines = [
            "- 这里汇总最近已投影章节最容易遗忘的运行时变化。",
            "",
        ]
        for info in latest:
            lines.append(f"### `{info.chapter}`")
            lines.extend([f"- 事实：{item}" for item in info.facts[:3]] or ["- 事实：无"])
            lines.extend([f"- 关系：{item}" for item in info.relationship_changes[:3]])
            lines.extend([f"- 未解决：{item}" for item in info.unresolved[:3]])
            lines.extend([f"- 下一章建议：{item}" for item in info.next_steps[:3]])
            lines.append("")
        body = "\n".join(lines).strip()
    upsert_managed_block(MEMORY_FILE, "PROJECTED_MEMORY", "自动投影摘要", body)


def refresh_hook_debts_block(chapters: List[ChapterInfo]) -> None:
    base_rows = parse_debt_table(HOOK_DEBTS_FILE)
    updated_rows, change_log = update_debt_rows(base_rows, chapters)
    write_text(HOOK_DEBTS_FILE, build_debt_table_markdown(updated_rows))
    body = (
        "\n".join([f"- {item}" for item in change_log])
        if change_log
        else "- 当前还没有从 `复盘.md` 自动识别到新增或兑现的债务。"
    )
    upsert_managed_block(HOOK_DEBTS_FILE, "PROJECTED_DEBTS", "自动投影变更", body)


def parse_debt_table(path: Path) -> List[dict]:
    rows = []
    for raw in read_text(path).splitlines():
        stripped = raw.strip()
        if not stripped.startswith("| "):
            continue
        if stripped.startswith("| 债务名 ") or stripped.startswith("| --- "):
            continue
        parts = [part.strip() for part in stripped.strip("|").split("|")]
        if len(parts) != 9:
            continue
        rows.append(
            {
                "name": parts[0],
                "type": parts[1],
                "first": parts[2],
                "state": parts[3],
                "window": parts[4],
                "actual": parts[5],
                "people": parts[6],
                "method": parts[7],
                "note": parts[8],
            }
        )
    return rows


def merge_text(old: str, new: str) -> str:
    return new or old


def merge_non_placeholder(old: str, new: str, placeholders: set[str]) -> str:
    if not new or new in placeholders:
        return old
    return new


def merge_state(old: str, new: str) -> str:
    if not new:
        return old
    if not old:
        return new
    return new if DEBT_STATE_PRIORITY.get(new, 0) >= DEBT_STATE_PRIORITY.get(old, 0) else old


def normalize_debt_row(row: dict) -> dict:
    return {
        "name": row.get("name", "").strip(),
        "type": row.get("type", "未分类").strip() or "未分类",
        "first": row.get("first", "").strip(),
        "state": row.get("state", "").strip() or "已埋下",
        "window": row.get("window", "").strip(),
        "actual": row.get("actual", "").strip(),
        "people": row.get("people", "").strip(),
        "method": row.get("method", "").strip(),
        "note": row.get("note", "").strip(),
    }


def build_debt_table_markdown(rows: List[dict]) -> str:
    lines = [
        "# 伏笔与债务追踪表",
        "",
        "> 这个文件只追踪“已埋下、待推进、待兑现、已兑现”的结构化债务。",
        "> 它不替代 `章节计划.md`，也不替代单章 `复盘.md`。",
        "",
        "## 状态说明",
        "- `已埋下`：已经明确落到章纲、章节闭环或状态层中的债务。",
        "- `待推进`：已经存在，但还需要中段继续加压。",
        "- `待兑现`：已经成熟，后续应进入回收区间。",
        "- `已兑现`：已在正式章节中回收。",
        "- `已废弃`：确认不再使用，但需要留痕，避免重复启用。",
        "",
        "## 当前债务总表",
        "",
        "| 债务名 | 类型 | 首次出现 | 当前状态 | 预计兑现区间 | 实际兑现章节 | 相关人物 | 兑现方式 | 备注 |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    rows = sorted(
        rows,
        key=lambda item: (
            DEBT_STATE_PRIORITY.get(item["state"], 99),
            item["name"],
        ),
    )
    for row in rows:
        lines.append(
            f"| {row['name']} | {row['type']} | {row['first']} | {row['state']} | "
            f"{row['window']} | {row['actual']} | {row['people']} | {row['method']} | {row['note']} |"
        )
    lines.extend(
        [
            "",
            "## 更新规则",
            "- 每章 `复盘.md` 完成后，检查是否有新债务需要入表。",
            "- 任何债务状态变化，都要同时更新 `故事状态.md` 或 `短期记忆.md` 的对应描述。",
            "- 如果某条债务已废弃，不删除，改为 `已废弃` 并写明原因。",
        ]
    )
    return "\n".join(lines)


def update_debt_rows(base_rows: List[dict], chapters: List[ChapterInfo]) -> Tuple[List[dict], List[str]]:
    row_map = {row["name"]: normalize_debt_row(row) for row in base_rows}
    change_log: List[str] = []
    for info in [item for item in chapters if item.final_status == "projected"]:
        for debt in info.debt_additions:
            name = debt["name"].strip()
            if not name:
                continue
            if name in row_map:
                row = row_map[name]
                old_state = row["state"]
                row["type"] = merge_non_placeholder(row["type"], debt["type"], {"未分类"})
                row["first"] = merge_text(row["first"], f"`{info.chapter}`")
                row["state"] = merge_state(row["state"], debt["state"])
                row["window"] = merge_text(row["window"], debt["window"])
                row["people"] = merge_text(row["people"], debt["people"])
                row["method"] = merge_text(row["method"], debt["method"])
                row["note"] = merge_text(row["note"], debt["note"])
                if row["state"] != old_state:
                    change_log.append(f"`{info.chapter}` 推进债务 `{name}`：{old_state} -> {row['state']}")
            else:
                row_map[name] = normalize_debt_row(
                    {
                        "name": name,
                        "type": debt["type"],
                        "first": f"`{info.chapter}`",
                        "state": debt["state"] or "已埋下",
                        "window": debt["window"],
                        "actual": debt["actual"],
                        "people": debt["people"],
                        "method": debt["method"],
                        "note": debt["note"],
                    }
                )
                change_log.append(f"`{info.chapter}` 新增债务 `{name}`")
        for debt in info.debt_resolutions:
            name = debt["name"].strip()
            if not name:
                continue
            if name not in row_map:
                row_map[name] = normalize_debt_row(
                    {
                        "name": name,
                        "type": debt["type"],
                        "first": "",
                        "state": "已兑现",
                        "window": debt["window"],
                        "actual": debt["actual"] or f"`{info.chapter}`",
                        "people": debt["people"],
                        "method": debt["method"],
                        "note": debt["note"] or "由复盘自动补建的已兑现债务",
                    }
                )
                change_log.append(f"`{info.chapter}` 补建并兑现债务 `{name}`")
                continue
            row = row_map[name]
            old_state = row["state"]
            row["state"] = "已兑现"
            row["actual"] = merge_text(row["actual"], debt["actual"] or f"`{info.chapter}`")
            row["type"] = merge_non_placeholder(row["type"], debt["type"], {"未分类"})
            row["window"] = merge_text(row["window"], debt["window"])
            row["people"] = merge_text(row["people"], debt["people"])
            row["method"] = merge_text(row["method"], debt["method"])
            row["note"] = merge_text(row["note"], debt["note"])
            change_log.append(f"`{info.chapter}` 兑现债务 `{name}`：{old_state} -> 已兑现")
    return list(row_map.values()), change_log


def heading_titles(path: Path, pattern: str = r"^##\s+(.*)$", limit: int | None = None) -> List[str]:
    titles = []
    for raw in read_text(path).splitlines():
        match = re.match(pattern, raw.strip())
        if match:
            titles.append(match.group(1).strip())
    if limit is not None:
        return titles[:limit]
    return titles


def build_dashboard_markdown(chapters: List[ChapterInfo], debts: List[dict]) -> str:
    active = [info.chapter for info in chapters if STATUS_ORDER[info.final_status] >= STATUS_ORDER["drafted"]]
    pending = []
    for info in chapters:
        if not info.draft_done:
            pending.append(f"`{info.chapter}/{DRAFT_FILE}` 待补正文")
        elif not info.review_done:
            pending.append(f"`{info.chapter}/{REVIEW_FILE}` 待补写后检查")
        elif not info.retro_done:
            pending.append(f"`{info.chapter}/{RETRO_FILE}` 待补事实沉淀")
        elif info.final_status != "projected":
            pending.append(f"`{info.chapter}` 已可接受，待执行自动投影")
    open_debts = [row for row in debts if row["state"] not in {"已兑现", "已废弃"}]
    order = {"待兑现": 1, "待推进": 2, "已埋下": 3}
    open_debts.sort(key=lambda row: (order.get(row["state"], 99), row["name"]))
    recent_projected = [info.chapter for info in chapters if info.final_status == "projected"][-5:]

    lines = [
        "# 写作总览面板",
        "",
        "> 这是自动刷新的总览面板，用于快速查看整体写作状态。",
        "",
        "## 当前写作进度",
        f"- 当前已发现章节目录：{', '.join(f'`{name}`' for name in active) if active else '无'}",
        f"- 当前已进入 `projected` 的章节：{', '.join(f'`{name}`' for name in recent_projected) if recent_projected else '无'}",
        "- 当前已建立的全局状态层：`故事状态 / 短期记忆 / 伏笔债务表 / 章节提交日志 / 检索索引`",
        "",
        "## 当前技能分工",
        "- `novel-consistency`：策划、设定、一致性统筹",
        "- `novel-write`：章节执行闭环",
        "- `novel-state`：写后状态投影与短期记忆维护",
        "",
        "## 当前高优先级未完成项",
    ]
    lines.extend([f"- {item}" for item in pending[:6]] or ["- 当前没有高优先级未完成项。"])
    lines.extend(["", "## 当前待兑现债务 Top 5"])
    lines.extend(
        [f"- {row['name']}：{row['state']}，预计 {row['window'] or '未填'}" for row in open_debts[:5]]
        or ["- 当前没有待兑现债务。"]
    )
    lines.extend(
        [
            "",
            "## 当前最该回看的文件",
            "- `outline/03_plot/章节计划.md`",
            "- `outline/02_characters/人物卡.md`",
            "- `outline/01_world/地图.md`",
            "- `outline/04_secrets/隐线逻辑.md`",
            "- `outline/05_style/文风指南.md`",
            "- `notes/故事状态.md`",
            "- `notes/短期记忆.md`",
            "- `notes/伏笔债务表.md`",
            "- `notes/章节提交日志.md`",
            "",
            "## 最近投影章节",
        ]
    )
    lines.extend([f"- `{name}`" for name in recent_projected] or ["- 当前还没有已投影章节。"])
    lines.extend(
        [
            "",
            "## 使用建议",
            "- 每次开始写新章前，先看这份面板，再决定回读哪些上游文件。",
            "- 每次执行 `project` 或 `refresh` 后，这份面板会自动重建。",
        ]
    )
    return "\n".join(lines)


def build_rag_index_markdown(chapters: List[ChapterInfo], debts: List[dict]) -> str:
    chapter_plan_heads = heading_titles(
        CHAPTER_PLAN_FILE,
        pattern=r"^###\s+(.*)$",
        limit=20,
    )
    character_heads = heading_titles(CHARACTERS_FILE, limit=16)
    relation_heads = heading_titles(RELATIONSHIP_FILE, limit=16)
    arc_heads = heading_titles(SECONDARY_ARCS_FILE, limit=12)
    core_heads = heading_titles(PREMISE_FILE, limit=8)
    open_debts = [row for row in debts if row["state"] not in {"已兑现", "已废弃"}]
    open_debts.sort(
        key=lambda row: (
            DEBT_STATE_PRIORITY.get(row["state"], 99),
            row["name"],
        )
    )
    chapter_status_lines = [
        f"- `{info.chapter}`：{info.final_status} / 正文={'是' if info.draft_done else '否'} / 审稿={'是' if info.review_done else '否'} / 复盘={'是' if info.retro_done else '否'}"
        for info in chapters
    ]
    grep_hints = [
        "第001章【今】",
        "慕容晏",
        "赫连云舒",
        "桓朔 <-> 慕容晏",
        "母亲这些年，把弟弟照看得很好",
        "慕容暗备聘礼",
    ]
    lines = [
        "# 轻量检索索引",
        "",
        "> 这是自动刷新的轻量检索入口，不替代全文检索。",
        "> 目标是让写作前更快知道“先读什么、先搜什么、先回看什么”。",
        "",
        "## 快速入口",
        "### 如果现在要写正文",
        "- `notes/写作面板.md`",
        "- `notes/短期记忆.md`",
        "- `notes/伏笔债务表.md`",
        "- `outline/03_plot/章节计划.md`",
        "- `outline/02_characters/人物卡.md`",
        "",
        "### 如果现在要查人设是否割裂",
        "- `outline/02_characters/人物卡.md`",
        "- `outline/02_characters/关系图.md`",
        "- `notes/故事状态.md`",
        "- `notes/短期记忆.md`",
        "",
        "### 如果现在要查伏笔和回收区间",
        "- `notes/伏笔债务表.md`",
        "- `notes/章节提交日志.md`",
        "- `outline/03_plot/章节计划.md`",
        "",
        "## 章节状态索引",
    ]
    lines.extend(chapter_status_lines or ["- 当前没有章节目录。"])
    lines.extend(["", "## 按章节检索"])
    for info in chapters:
        lines.append(f"### `{info.chapter}`")
        lines.append(f"- `chapters/{info.chapter}/{PREWRITE_FILE}`")
        lines.append(f"- `chapters/{info.chapter}/{SCENE_CARDS_FILE}`")
        lines.append(f"- `chapters/{info.chapter}/{DRAFT_FILE}`")
        lines.append(f"- `chapters/{info.chapter}/{REVIEW_FILE}`")
        lines.append(f"- `chapters/{info.chapter}/{RETRO_FILE}`")
    lines.extend(["", "## 按任务检索", "### 如果要继续推进当前开篇章节"])
    active_chapter = chapters[0].chapter if chapters else "ch_001"
    lines.extend(
        [
            f"- `chapters/{active_chapter}/{PREWRITE_FILE}`",
            f"- `chapters/{active_chapter}/{SCENE_CARDS_FILE}`",
            "- `outline/03_plot/章节计划.md`",
            "- `outline/02_characters/人物卡.md`",
            "- `outline/01_world/地图.md`",
            "- `notes/故事状态.md`",
            "- `notes/短期记忆.md`",
            "- `notes/伏笔债务表.md`",
            "",
            "### 如果要处理旧案 / 暗线 / 不能提前说破的信息",
            "- `outline/04_secrets/隐线逻辑.md`",
            "- `outline/03_plot/故事线.md`",
            "- `outline/03_plot/时间线.md`",
            "- `notes/伏笔债务表.md`",
            "",
            "### 如果要查当前流程卡在哪",
            "- `notes/章节提交日志.md`",
            "- `notes/写作面板.md`",
            "- `notes/故事状态.md`",
            "",
            "## 按人物检索",
        ]
    )
    lines.extend([f"- `{title}`" for title in character_heads] or ["- 暂无人物索引。"])
    lines.extend(["", "## 按关系检索"])
    lines.extend([f"- `{title}`" for title in relation_heads] or ["- 暂无关系索引。"])
    lines.extend(["", "## 按债务检索"])
    lines.extend(
        [
            f"- `{row['name']}`：{row['state']} / 区间={row['window'] or '未填'} / 人物={row['people'] or '未填'}"
            for row in open_debts[:12]
        ]
        or ["- 当前没有待检索债务。"]
    )
    lines.extend(["", "## 按支线检索"])
    lines.extend([f"- `{title}`" for title in arc_heads] or ["- 暂无支线索引。"])
    lines.extend(
        [
            "",
            "## 按人物弧光检索",
            "- `outline/03_plot/arcs/女主弧光.md`",
            "- `outline/03_plot/arcs/男主弧光.md`",
        ]
    )
    lines.extend(["", "## 按世界规则检索"])
    lines.extend(
        [
            "- `outline/00_core/故事前提.md`",
            "- `outline/00_core/主题.md`",
            "- `outline/00_core/基调.md`",
            "- `outline/01_world/世界观.md`",
            "- `outline/01_world/地图.md`",
            "- `outline/01_world/势力.md`",
            "- `outline/01_world/政务机制.md`",
            "- `outline/01_world/权力结构.md`",
            "- `outline/04_secrets/隐线逻辑.md`",
            "- `outline/04_secrets/诏令流转.md`",
        ]
    )
    lines.extend(
        [
            "",
            "## 按文风检索",
            "- `outline/05_style/文风指南.md`",
            "- `outline/05_style/文风样章.md`",
            "- `notes/写作日志.md`",
        ]
    )
    lines.extend(["", "## 核心合同提示"])
    lines.extend([f"- `{title}`" for title in core_heads] or ["- 当前未抽到故事前提标题。"])
    lines.extend(["", "## 按章纲片段检索"])
    lines.extend([f"- `{title}`" for title in chapter_plan_heads] or ["- 暂无章纲索引。"])
    lines.extend(
        [
            "",
            "## 按状态检索",
            "- `notes/短期记忆.md`：最近最容易忘的",
            "- `notes/故事状态.md`：当前长期运行时状态",
            "- `notes/伏笔债务表.md`：当前待兑现伏笔 / 债务",
            "- `notes/章节提交日志.md`：当前章节提交状态",
            "- `notes/写作面板.md`：当前整体总览",
            "",
            "## 常用 grep 关键词",
        ]
    )
    lines.extend([f"- `{item}`" for item in grep_hints])
    lines.extend(
        [
            "",
            "## 更新规则",
            "- 执行 `python3 scripts/novelctl.py refresh` 会重建这份索引。",
            "- 执行 `python3 scripts/novelctl.py project <chapter>` 会在投影后顺带刷新这份索引。",
        ]
    )
    return "\n".join(lines)


def refresh_views(chapters: List[ChapterInfo]) -> None:
    write_text(COMMIT_FILE, build_commit_markdown(chapters))
    refresh_story_state_block(chapters)
    refresh_memory_block(chapters)
    refresh_hook_debts_block(chapters)
    debts = parse_debt_table(HOOK_DEBTS_FILE)
    write_text(DASHBOARD_FILE, build_dashboard_markdown(chapters, debts))
    write_text(RAG_INDEX_FILE, build_rag_index_markdown(chapters, debts))


def cmd_refresh(_: argparse.Namespace) -> None:
    chapters = collect_all_chapters()
    refresh_views(chapters)
    print("已刷新章节提交日志、写作面板、检索索引与各状态文件中的自动投影块。")


def cmd_project(args: argparse.Namespace) -> None:
    overrides: Dict[str, str] = {}
    if args.status != "auto":
        overrides[args.chapter] = args.status
    else:
        info = collect_chapter_info(
            CHAPTERS_DIR / args.chapter,
            parse_commit_rows(read_text(COMMIT_FILE)),
            {},
        )
        if info.detected_status == "accepted":
            overrides[args.chapter] = "projected"
    chapters = collect_all_chapters(overrides)
    refresh_views(chapters)
    selected = next((item for item in chapters if item.chapter == args.chapter), None)
    if selected is None:
        raise SystemExit(f"找不到章节目录：{args.chapter}")
    print(f"{args.chapter} -> {selected.final_status}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="轻量小说运行时 CLI。")
    subparsers = parser.add_subparsers(dest="command", required=True)

    refresh = subparsers.add_parser("refresh", help="重建提交日志、面板、索引与自动投影块。")
    refresh.set_defaults(func=cmd_refresh)

    project = subparsers.add_parser("project", help="投影某一章，并顺带刷新面板与索引。")
    project.add_argument("chapter", help="章节目录名，例如 ch_001")
    project.add_argument(
        "--status",
        choices=["auto", "drafted", "reviewed", "accepted", "projected"],
        default="auto",
        help="默认 auto；当章节满足条件时会自动提升到 projected。",
    )
    project.set_defaults(func=cmd_project)
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
