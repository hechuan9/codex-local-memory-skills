#!/usr/bin/env python3
import json
from collections import defaultdict
from pathlib import Path
import sys

SCRIPT_DIR = Path(__file__).resolve().parent
SHARED = SCRIPT_DIR.parents[1] / "_shared" / "scripts"
sys.path.insert(0, str(SHARED))

from memory_store import (  # noqa: E402
    append_event,
    choose_entry_dir,
    ensure_memory_dirs,
    ignored_ids_from_events,
    is_active_entry,
    load_entries,
    now_iso,
    parser_common,
    read_events,
    render_entry,
    repo_all_tombstones,
    resolve_memory_root,
    stable_id,
    tag_tombstones,
    tokenize,
    update_index,
)


def cluster_key(conclusion: str) -> str:
    stop = {"决定", "规则", "约束", "长期", "偏好", "必须", "禁止"}
    toks = [t for t in tokenize(conclusion) if t not in stop]
    if not toks:
        toks = tokenize(conclusion)
    return " ".join(sorted(set(toks))[:8])


def run() -> None:
    parser = parser_common("Consolidate duplicated memory entries")
    parser.add_argument("--repo-slug")
    parser.add_argument("--global", action="store_true", dest="use_global")
    args = parser.parse_args()

    if bool(args.repo_slug) == bool(args.use_global):
        raise ValueError("必须且只能选择一种作用域：--repo-slug 或 --global")

    scope = "global" if args.use_global else "repo"
    repo_slug = None if args.use_global else args.repo_slug

    root = resolve_memory_root(args.memory_root)
    ensure_memory_dirs(root, repo_slug)

    events = read_events(root)
    ignored_ids = ignored_ids_from_events(events)
    tomb_tags = tag_tombstones(events)
    tomb_repos = repo_all_tombstones(events)

    entries = load_entries(root, repo_slug)
    active = [
        e for e in entries
        if is_active_entry(e, ignored_ids, tomb_tags, tomb_repos)
        and e["meta"].get("scope") == scope
        and (scope == "global" or e["meta"].get("repo_slug") == repo_slug)
    ]

    groups = defaultdict(list)
    for e in active:
        groups[cluster_key(e["sections"].get("结论", ""))].append(e)

    merged_count = 0
    archived_count = 0
    kept_count = len(active)

    for _, group in groups.items():
        if len(group) < 2:
            continue

        merged_count += 1
        old_ids = [str(x["meta"].get("id")) for x in group]
        conclusions = list(dict.fromkeys(x["sections"].get("结论", "") for x in group))
        constraints = list(dict.fromkeys(x["sections"].get("约束", "") for x in group))
        basis = list(dict.fromkeys(x["sections"].get("依据", "") for x in group))
        tags = sorted(set(t for x in group for t in (x["meta"].get("tags") or [])))

        new_id = stable_id(" ".join(conclusions))
        meta = {
            "id": new_id,
            "scope": scope,
            "repo_slug": repo_slug,
            "timestamp": now_iso(),
            "confidence": 0.92,
            "tags": tags,
            "source_ref": "consolidate://local",
            "status": "active",
            "merged_from": old_ids,
        }
        merged_conclusion = "；".join(conclusions)
        merged_constraints = "；".join(constraints)
        merged_basis = "；".join(basis)
        content = render_entry(meta, merged_conclusion, merged_constraints, merged_basis)

        entry_dir = choose_entry_dir(root, scope, repo_slug or "")
        out_path = entry_dir / f"{new_id}.md"
        out_path.write_text(content, encoding="utf-8")
        update_index(root, new_id, scope, repo_slug)
        append_event(root, {"type": "archive-ids", "ids": old_ids, "merged_into": new_id})
        archived_count += len(old_ids)
        kept_count += 1

    print(json.dumps({
        "status": "ok",
        "merged": merged_count,
        "archived": archived_count,
        "kept": kept_count,
    }, ensure_ascii=False))


if __name__ == "__main__":
    run()
