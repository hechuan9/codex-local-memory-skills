#!/usr/bin/env python3
import json
from pathlib import Path
import sys

SCRIPT_DIR = Path(__file__).resolve().parent
SHARED = SCRIPT_DIR.parents[1] / "_shared" / "scripts"
sys.path.insert(0, str(SHARED))

from memory_store import (  # noqa: E402
    append_event,
    ensure_memory_dirs,
    ignored_ids_from_events,
    is_active_entry,
    load_entries,
    parser_common,
    read_events,
    repo_all_tombstones,
    resolve_memory_root,
    tag_tombstones,
)


def run() -> None:
    parser = parser_common("Soft-delete memory entries via tombstone events")
    parser.add_argument("--id")
    parser.add_argument("--tag")
    parser.add_argument("--repo-slug")
    parser.add_argument("--all", action="store_true")
    args = parser.parse_args()

    has_id = bool(args.id)
    has_tag = bool(args.tag)
    has_repo_all = bool(args.repo_slug and args.all)
    if sum([has_id, has_tag, has_repo_all]) != 1:
        raise ValueError("必须且只能提供一种删除方式：--id 或 --tag 或 --repo-slug + --all")

    target_repo = args.repo_slug if args.repo_slug else None
    root = resolve_memory_root(args.memory_root)
    ensure_memory_dirs(root, target_repo)

    events = read_events(root)
    ignored_ids = ignored_ids_from_events(events)
    tomb_tags = tag_tombstones(events)
    tomb_repos = repo_all_tombstones(events)

    entries = load_entries(root, target_repo)
    active = [e for e in entries if is_active_entry(e, ignored_ids, tomb_tags, tomb_repos)]

    affected = 0
    if has_id:
        affected = 1 if any(str(e["meta"].get("id")) == args.id for e in active) else 0
        append_event(root, {"type": "tombstone-id", "id": args.id})
    elif has_tag:
        affected = sum(1 for e in active if args.tag in (e["meta"].get("tags") or []))
        append_event(root, {"type": "tombstone-tag", "tag": args.tag})
    else:
        affected = sum(1 for e in active if e["meta"].get("repo_slug") == args.repo_slug)
        append_event(root, {"type": "tombstone-repo-all", "repo_slug": args.repo_slug})

    print(json.dumps({
        "status": "ok",
        "affected": affected,
    }, ensure_ascii=False))


if __name__ == "__main__":
    run()
