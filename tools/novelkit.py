#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Iterable, List, Tuple

KIT_ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = KIT_ROOT / 'manifest.json'
VERSION_PATH = KIT_ROOT / 'VERSION'
LOCK_FILE = '.novelkit-lock.json'
TEXT_EXTENSIONS = {'.md', '.py', '.json', '.txt', '.yml', '.yaml', '.toml', '.gitignore'}
ALLOWED_EXISTING_ITEMS = {'.git'}
LEGACY_PATH_ALIASES = {
    'README.md': '项目说明.md',
    'notes/README.md': 'notes/说明.md',
    'notes/story_state.md': 'notes/故事状态.md',
    'notes/memory_scratchpad.md': 'notes/短期记忆.md',
    'notes/hook_debts.md': 'notes/伏笔债务表.md',
    'notes/chapter_commits.md': 'notes/章节提交日志.md',
    'notes/dashboard.md': 'notes/写作面板.md',
    'notes/rag_index.md': 'notes/检索索引.md',
    'notes/writing_log.md': 'notes/写作日志.md',
    'chapters/_templates/README.md': 'chapters/_templates/说明.md',
    'chapters/_templates/chapter_prewrite.md': 'chapters/_templates/写前任务书模板.md',
    'chapters/_templates/scene_card.md': 'chapters/_templates/场景卡模板.md',
    'chapters/_templates/chapter_review.md': 'chapters/_templates/审稿模板.md',
    'chapters/_templates/chapter_retro.md': 'chapters/_templates/复盘模板.md',
    'outline/00_core/premise.md': 'outline/00_core/故事前提.md',
    'outline/00_core/theme.md': 'outline/00_core/主题.md',
    'outline/00_core/tone.md': 'outline/00_core/基调.md',
    'outline/01_world/factions.md': 'outline/01_world/势力.md',
    'outline/01_world/map.md': 'outline/01_world/地图.md',
    'outline/01_world/political_mechanics.md': 'outline/01_world/政务机制.md',
    'outline/01_world/state_structure.md': 'outline/01_world/权力结构.md',
    'outline/01_world/world.md': 'outline/01_world/世界观.md',
    'outline/02_characters/characters.md': 'outline/02_characters/人物卡.md',
    'outline/02_characters/relationship_map.md': 'outline/02_characters/关系图.md',
    'outline/03_plot/arcs/arc_female_lead.md': 'outline/03_plot/arcs/女主弧光.md',
    'outline/03_plot/arcs/arc_male_lead.md': 'outline/03_plot/arcs/男主弧光.md',
    'outline/03_plot/chapter_plan.md': 'outline/03_plot/章节计划.md',
    'outline/03_plot/secondary_arcs.md': 'outline/03_plot/支线.md',
    'outline/03_plot/storylines.md': 'outline/03_plot/故事线.md',
    'outline/03_plot/timeline.md': 'outline/03_plot/时间线.md',
    'outline/04_secrets/edict_flow.md': 'outline/04_secrets/诏令流转.md',
    'outline/04_secrets/hidden_logic.md': 'outline/04_secrets/隐线逻辑.md',
    'outline/05_style/sample_prose.md': 'outline/05_style/文风样章.md',
    'outline/05_style/style_guide.md': 'outline/05_style/文风指南.md',
}
CURRENT_TO_LEGACY_PATHS = {current: legacy for legacy, current in LEGACY_PATH_ALIASES.items()}
DEFAULT_USER_OWNED_FILES = {
    '项目说明.md',
    'novel-bootstrap.md',
    '资料索引.md',
    'outline/00_core/故事前提.md',
    'outline/00_core/主题.md',
    'outline/03_plot/故事线.md',
}


@dataclass
class ManagedEntry:
    relative_path: str
    source_path: Path


class NovelKitError(RuntimeError):
    pass


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def read_text(path: Path) -> str:
    return path.read_text(encoding='utf-8')


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding='utf-8')


def sha256_bytes(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def file_sha256(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def version() -> str:
    return read_text(VERSION_PATH).strip()


def load_manifest() -> dict:
    return json.loads(read_text(MANIFEST_PATH))


def skeleton_root() -> Path:
    return KIT_ROOT / load_manifest()['project_root']


def normalize_lock_paths(lock: dict) -> dict:
    managed_files = {}
    for relative_path, digest in lock.get('managed_files', {}).items():
        managed_files[LEGACY_PATH_ALIASES.get(relative_path, relative_path)] = digest
    lock['managed_files'] = managed_files
    lock['user_owned_files'] = sorted(
        {
            LEGACY_PATH_ALIASES.get(relative_path, relative_path)
            for relative_path in lock.get('user_owned_files', [])
        }
    )
    return lock


def iter_skeleton_files() -> Iterable[ManagedEntry]:
    root = skeleton_root()
    for path in sorted(root.rglob('*')):
        if '__pycache__' in path.parts:
            continue
        if path.suffix == '.pyc':
            continue
        if path.is_file():
            yield ManagedEntry(str(path.relative_to(root)), path)


def render_content(path: Path, project_title: str) -> bytes:
    raw = path.read_bytes()
    if path.name == '.gitignore' or path.suffix in TEXT_EXTENSIONS:
        text = raw.decode('utf-8')
        text = text.replace('{{PROJECT_TITLE}}', project_title)
        return text.encode('utf-8')
    return raw


def ensure_directory_ready_for_init(path: Path) -> None:
    if not path.exists():
        return
    disallowed = [item.name for item in path.iterdir() if item.name not in ALLOWED_EXISTING_ITEMS]
    if disallowed:
        joined = ', '.join(sorted(disallowed))
        raise NovelKitError(f'当前目录不是空目录，不能直接初始化：{path}；发现 {joined}')


def load_lock(project_root: Path) -> dict:
    lock_path = project_root / LOCK_FILE
    if not lock_path.exists():
        raise NovelKitError(f'缺少锁文件: {lock_path}')
    return normalize_lock_paths(json.loads(read_text(lock_path)))


def save_lock(project_root: Path, payload: dict) -> None:
    write_text(project_root / LOCK_FILE, json.dumps(payload, ensure_ascii=False, indent=2) + '\n')


def relative_symlink_target(link_path: Path, target_path: Path) -> str:
    return os.path.relpath(target_path, start=link_path.parent)


def ensure_skill_links(project_root: Path) -> Dict[str, str]:
    manifest = load_manifest()
    result = {}
    for link_relative, target_relative in manifest['skill_links'].items():
        link_path = project_root / link_relative
        target_path = KIT_ROOT / target_relative
        link_path.parent.mkdir(parents=True, exist_ok=True)
        if link_path.exists() or link_path.is_symlink():
            if link_path.is_dir() and not link_path.is_symlink():
                shutil.rmtree(link_path)
            else:
                link_path.unlink()
        link_path.symlink_to(relative_symlink_target(link_path, target_path))
        result[link_relative] = str(target_path)
    return result


def resolve_managed_path(project_root: Path, relative_path: str) -> Path:
    preferred = project_root / relative_path
    if preferred.exists():
        return preferred
    legacy_relative = CURRENT_TO_LEGACY_PATHS.get(relative_path)
    if legacy_relative:
        legacy = project_root / legacy_relative
        if legacy.exists():
            return legacy
    return preferred


def install_skeleton(project_root: Path, project_title: str) -> Dict[str, str]:
    hashes: Dict[str, str] = {}
    for entry in iter_skeleton_files():
        destination = project_root / entry.relative_path
        payload = render_content(entry.source_path, project_title)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(payload)
        hashes[entry.relative_path] = sha256_bytes(payload)
    return hashes


def make_lock(project_root: Path, project_title: str, managed_files: Dict[str, str], skill_links: Dict[str, str]) -> dict:
    return {
        'kit_name': 'novel-kit',
        'kit_version': version(),
        'installed_at': now_iso(),
        'project_root': str(project_root),
        'project_title': project_title,
        'managed_files': managed_files,
        'skill_links': skill_links,
        'user_owned_files': sorted(DEFAULT_USER_OWNED_FILES),
    }


def fill_placeholder(path: Path, marker: str, value: str) -> None:
    if not value:
        return
    if not path.exists():
        return
    text = read_text(path)
    text = text.replace(marker, value)
    write_text(path, text)


def seed_brief(project_root: Path, brief: str) -> None:
    cleaned = brief.strip()
    if not cleaned:
        return
    fill_placeholder(project_root / 'outline/00_core/故事前提.md', '## 一句话故事', f'## 一句话故事\n\n{cleaned}')
    fill_placeholder(project_root / 'outline/00_core/主题.md', '## 主命题', f'## 主命题\n\n- 从这段设想里提炼主命题：{cleaned}')
    fill_placeholder(project_root / 'outline/03_plot/故事线.md', '## 主线', f'## 主线\n\n- 根据这段设想先展开主线：{cleaned}')
    fill_placeholder(project_root / 'novel-bootstrap.md', '- 一句话设想：', f'- 一句话设想：{cleaned}')
    readme = project_root / '项目说明.md'
    if readme.exists():
        text = read_text(readme).rstrip() + f'\n\n## 启动简述\n\n{cleaned}\n'
        write_text(readme, text)


def initialize_project(project_root: Path, project_title: str, brief: str) -> None:
    project_root.mkdir(parents=True, exist_ok=True)
    ensure_directory_ready_for_init(project_root)
    managed_files = install_skeleton(project_root, project_title)
    skill_links = ensure_skill_links(project_root)
    seed_brief(project_root, brief)
    if brief:
        managed_files['项目说明.md'] = file_sha256(project_root / '项目说明.md')
        managed_files['novel-bootstrap.md'] = file_sha256(project_root / 'novel-bootstrap.md')
        managed_files['outline/00_core/故事前提.md'] = file_sha256(project_root / 'outline/00_core/故事前提.md')
        managed_files['outline/00_core/主题.md'] = file_sha256(project_root / 'outline/00_core/主题.md')
        managed_files['outline/03_plot/故事线.md'] = file_sha256(project_root / 'outline/03_plot/故事线.md')
    save_lock(project_root, make_lock(project_root, project_title, managed_files, skill_links))


def print_post_init_hints(project_root: Path) -> None:
    print('')
    print('建议先看：')
    print(f'  - {project_root / "KIT_CAPABILITIES.md"}')
    print(f'  - {project_root / "novel-bootstrap.md"}')
    print(f'  - {project_root / "资料索引.md"}')
    print('')
    print('建议下一步：')
    print('  - 先看 KIT_CAPABILITIES.md，确认当前 kit 的能力边界、动态骨架原则和工作模式。')
    print('  - 再从 novel-bootstrap.md 开始，逐轮补题材、背景、人物、主线与真正需要的真源。')


def cmd_new(args: argparse.Namespace) -> None:
    project_root = Path(args.project_root).resolve()
    project_title = args.name or project_root.name
    initialize_project(project_root, project_title, args.brief or '')
    print(f'已创建项目：{project_root}')
    print(f'项目名：{project_title}')
    print(f'安装的 kit 版本：{version()}')
    if args.brief:
        print('已根据 brief 预填故事前提、主题、故事线与 novel-bootstrap。')
    print_post_init_hints(project_root)


def cmd_init_here(args: argparse.Namespace) -> None:
    project_root = Path.cwd().resolve()
    project_title = args.name or project_root.name
    initialize_project(project_root, project_title, args.brief or '')
    print(f'已初始化当前目录：{project_root}')
    print(f'项目名：{project_title}')
    print(f'安装的 kit 版本：{version()}')
    if args.brief:
        print('已根据 brief 预填故事前提、主题、故事线与 novel-bootstrap。')
    print_post_init_hints(project_root)


def classify_file(project_root: Path, relative_path: str, recorded_hash: str) -> Tuple[str, str | None]:
    path = resolve_managed_path(project_root, relative_path)
    if not path.exists():
        return 'missing', None
    current_hash = file_sha256(path)
    if current_hash == recorded_hash:
        return 'clean', current_hash
    return 'modified', current_hash


def check_skill_links(project_root: Path, lock: dict) -> List[str]:
    messages = []
    for link_relative, expected_target in lock['skill_links'].items():
        path = project_root / link_relative
        if not path.exists() and not path.is_symlink():
            messages.append(f'[broken] {link_relative}: missing')
            continue
        if not path.is_symlink():
            messages.append(f'[broken] {link_relative}: not a symlink')
            continue
        actual = str((path.parent / os.readlink(path)).resolve())
        if actual != expected_target:
            messages.append(f'[broken] {link_relative}: points to {actual}')
        else:
            messages.append(f'[ok] {link_relative}')
    return messages


def cmd_check(args: argparse.Namespace) -> None:
    project_root = Path(args.project_root).resolve()
    lock = load_lock(project_root)
    print(f'项目：{project_root}')
    print(f'项目安装的 kit 版本：{lock["kit_version"]}')
    print(f'当前仓库的 kit 版本：{version()}')
    print('')
    print('受管文件：')
    clean = modified = missing = 0
    for relative_path, recorded_hash in lock['managed_files'].items():
        status, _ = classify_file(project_root, relative_path, recorded_hash)
        if status == 'clean':
            clean += 1
        elif status == 'modified':
            modified += 1
        else:
            missing += 1
        print(f'  [{status}] {relative_path}')
    print('')
    print('Skill 链接：')
    for message in check_skill_links(project_root, lock):
        print(f'  {message}')
    print('')
    print(f'汇总：clean={clean}, modified={modified}, missing={missing}')


def cmd_check_here(_: argparse.Namespace) -> None:
    class Args:
        project_root = str(Path.cwd().resolve())
    cmd_check(Args())


def upgrade_files(project_root: Path, lock: dict, force: bool) -> Tuple[List[str], List[str], List[str]]:
    project_title = lock.get('project_title', project_root.name)
    new_hashes = dict(lock['managed_files'])
    upgraded: List[str] = []
    skipped: List[str] = []
    restored: List[str] = []
    user_owned = set(lock.get('user_owned_files', []))
    current_entries = {entry.relative_path: entry for entry in iter_skeleton_files()}

    for relative_path, entry in current_entries.items():
        destination = project_root / relative_path
        new_payload = render_content(entry.source_path, project_title)
        new_hash = sha256_bytes(new_payload)
        recorded_hash = lock['managed_files'].get(relative_path)
        legacy_relative = CURRENT_TO_LEGACY_PATHS.get(relative_path)
        legacy_destination = project_root / legacy_relative if legacy_relative else None
        if not destination.exists():
            if legacy_destination and legacy_destination.exists():
                current_hash = file_sha256(legacy_destination)
                if not force and relative_path in user_owned:
                    new_hashes[relative_path] = current_hash
                    skipped.append(relative_path)
                    continue
                if recorded_hash is not None and (force or current_hash == recorded_hash):
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    destination.write_bytes(new_payload)
                    new_hashes.pop(legacy_relative, None)
                    new_hashes[relative_path] = new_hash
                    upgraded.append(relative_path)
                    continue
                if force or current_hash == recorded_hash:
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    destination.write_bytes(new_payload)
                    new_hashes.pop(legacy_relative, None)
                    new_hashes[relative_path] = new_hash
                    upgraded.append(relative_path)
                    continue
                skipped.append(relative_path)
                new_hashes[relative_path] = recorded_hash or current_hash
                continue
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(new_payload)
            new_hashes[relative_path] = new_hash
            restored.append(relative_path)
            continue
        current_hash = file_sha256(destination)
        if not force and relative_path in user_owned:
            new_hashes[relative_path] = current_hash
            skipped.append(relative_path)
            continue
        if force or recorded_hash is None or current_hash == recorded_hash:
            destination.write_bytes(new_payload)
            new_hashes[relative_path] = new_hash
            upgraded.append(relative_path)
        else:
            skipped.append(relative_path)
            new_hashes[relative_path] = recorded_hash

    lock['managed_files'] = new_hashes
    lock['kit_version'] = version()
    lock['installed_at'] = now_iso()
    return upgraded, skipped, restored


def run_upgrade(project_root: Path, force: bool) -> None:
    lock = load_lock(project_root)
    skill_links = ensure_skill_links(project_root)
    upgraded, skipped, restored = upgrade_files(project_root, lock, force)
    lock['skill_links'] = skill_links
    save_lock(project_root, lock)
    print(f'已升级项目：{project_root}')
    print(f'kit 版本：{version()}')
    print(f'已更新文件数：{len(upgraded)}')
    print(f'已补回文件数：{len(restored)}')
    print(f'已跳过文件数：{len(skipped)}')
    if upgraded:
        print('')
        print('已更新：')
        for item in upgraded:
            print(f'  - {item}')
    if restored:
        print('')
        print('已补回：')
        for item in restored:
            print(f'  - {item}')
    if skipped:
        print('')
        print('已跳过（项目内已修改）：')
        for item in skipped:
            print(f'  - {item}')


def cmd_upgrade(args: argparse.Namespace) -> None:
    project_root = Path(args.project_root).resolve()
    run_upgrade(project_root, args.force)


def cmd_sync_here(args: argparse.Namespace) -> None:
    project_root = Path.cwd().resolve()
    run_upgrade(project_root, args.force)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description='novel-kit 小说项目初始化与升级工具')
    subparsers = parser.add_subparsers(dest='command', required=True)

    new = subparsers.add_parser('new', help='从 kit 骨架创建一个新的小说项目')
    new.add_argument('project_root', help='新项目目录的绝对路径')
    new.add_argument('--name', help='写入 项目说明.md 的项目显示名')
    new.add_argument('--brief', help='可选的一句话设想，用于预填故事前提等起手文件')
    new.set_defaults(func=cmd_new)

    init_here = subparsers.add_parser('init-here', help='把当前目录初始化成一个新的小说项目')
    init_here.add_argument('--name', help='写入 项目说明.md 的项目显示名')
    init_here.add_argument('--brief', help='可选的一句话设想，用于预填故事前提等起手文件')
    init_here.set_defaults(func=cmd_init_here)

    check = subparsers.add_parser('check', help='检查项目中的受管文件与 skill 链接状态')
    check.add_argument('project_root', help='现有小说项目的绝对路径')
    check.set_defaults(func=cmd_check)

    check_here = subparsers.add_parser('check-here', help='检查当前目录这个项目的状态')
    check_here.set_defaults(func=cmd_check_here)

    upgrade = subparsers.add_parser('upgrade', help='把项目升级到最新 kit 版本')
    upgrade.add_argument('project_root', help='现有小说项目的绝对路径')
    upgrade.add_argument('--force', action='store_true', help='覆盖本地已修改的受管文件')
    upgrade.set_defaults(func=cmd_upgrade)

    sync_here = subparsers.add_parser('sync-here', help='修复当前目录的 skill 链接并补回缺失骨架文件')
    sync_here.add_argument('--force', action='store_true', help='覆盖本地已修改的受管文件')
    sync_here.set_defaults(func=cmd_sync_here)
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    try:
        args.func(args)
    except NovelKitError as exc:
        raise SystemExit(str(exc))


if __name__ == '__main__':
    main()
