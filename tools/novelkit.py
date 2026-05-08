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


def ensure_directory_empty(path: Path) -> None:
    if path.exists() and any(path.iterdir()):
        raise NovelKitError(f'目标目录不为空: {path}')


def load_lock(project_root: Path) -> dict:
    lock_path = project_root / LOCK_FILE
    if not lock_path.exists():
        raise NovelKitError(f'缺少锁文件: {lock_path}')
    return json.loads(read_text(lock_path))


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
            if link_path.is_symlink() or link_path.is_file() or link_path.is_dir():
                if link_path.is_dir() and not link_path.is_symlink():
                    shutil.rmtree(link_path)
                else:
                    link_path.unlink()
        link_path.symlink_to(relative_symlink_target(link_path, target_path))
        result[link_relative] = str(target_path)
    return result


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
    }


def cmd_new(args: argparse.Namespace) -> None:
    project_root = Path(args.project_root).resolve()
    project_title = args.name or project_root.name
    project_root.mkdir(parents=True, exist_ok=True)
    ensure_directory_empty(project_root)
    managed_files = install_skeleton(project_root, project_title)
    skill_links = ensure_skill_links(project_root)
    save_lock(project_root, make_lock(project_root, project_title, managed_files, skill_links))
    print(f'Created project: {project_root}')
    print(f'Project title: {project_title}')
    print(f'Installed kit version: {version()}')


def classify_file(project_root: Path, relative_path: str, recorded_hash: str) -> Tuple[str, str | None]:
    path = project_root / relative_path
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
    print(f'Project: {project_root}')
    print(f'Installed kit version: {lock["kit_version"]}')
    print(f'Current kit version:   {version()}')
    print('')
    print('Managed files:')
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
    print('Skill links:')
    for message in check_skill_links(project_root, lock):
        print(f'  {message}')
    print('')
    print(f'Summary: clean={clean}, modified={modified}, missing={missing}')


def upgrade_files(project_root: Path, lock: dict, force: bool) -> Tuple[List[str], List[str], List[str]]:
    project_title = lock.get('project_title', project_root.name)
    new_hashes = dict(lock['managed_files'])
    upgraded: List[str] = []
    skipped: List[str] = []
    restored: List[str] = []
    current_entries = {entry.relative_path: entry for entry in iter_skeleton_files()}

    for relative_path, entry in current_entries.items():
        destination = project_root / relative_path
        new_payload = render_content(entry.source_path, project_title)
        new_hash = sha256_bytes(new_payload)
        recorded_hash = lock['managed_files'].get(relative_path)
        if not destination.exists():
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(new_payload)
            new_hashes[relative_path] = new_hash
            restored.append(relative_path)
            continue
        current_hash = file_sha256(destination)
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


def cmd_upgrade(args: argparse.Namespace) -> None:
    project_root = Path(args.project_root).resolve()
    lock = load_lock(project_root)
    skill_links = ensure_skill_links(project_root)
    upgraded, skipped, restored = upgrade_files(project_root, lock, args.force)
    lock['skill_links'] = skill_links
    save_lock(project_root, lock)
    print(f'Upgraded project: {project_root}')
    print(f'Kit version: {version()}')
    print(f'Updated files: {len(upgraded)}')
    print(f'Restored files: {len(restored)}')
    print(f'Skipped files: {len(skipped)}')
    if upgraded:
        print('')
        print('Updated:')
        for item in upgraded:
            print(f'  - {item}')
    if restored:
        print('')
        print('Restored:')
        for item in restored:
            print(f'  - {item}')
    if skipped:
        print('')
        print('Skipped (locally modified):')
        for item in skipped:
            print(f'  - {item}')


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description='novel-kit project bootstrap and upgrade tool')
    subparsers = parser.add_subparsers(dest='command', required=True)

    new = subparsers.add_parser('new', help='Create a new novel project from the kit skeleton')
    new.add_argument('project_root', help='Absolute path to the new project directory')
    new.add_argument('--name', help='Project display name written into README')
    new.set_defaults(func=cmd_new)

    check = subparsers.add_parser('check', help='Check managed files and skill links for a project')
    check.add_argument('project_root', help='Absolute path to an existing novel project')
    check.set_defaults(func=cmd_check)

    upgrade = subparsers.add_parser('upgrade', help='Upgrade a project to the latest kit version')
    upgrade.add_argument('project_root', help='Absolute path to an existing novel project')
    upgrade.add_argument('--force', action='store_true', help='Overwrite locally modified managed files')
    upgrade.set_defaults(func=cmd_upgrade)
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
