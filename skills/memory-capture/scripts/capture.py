#!/usr/bin/env python3
import json
from pathlib import Path
import sys

SCRIPT_DIR = Path(__file__).resolve().parent
SHARED = SCRIPT_DIR.parents[1] / "_shared" / "scripts"
sys.path.insert(0, str(SHARED))

from memory_store import (  # noqa: E402
    choose_entry_dir,
    detect_scope,
    ensure_memory_dirs,
    extract_decision,
    extract_tags,
    find_duplicate,
    load_entries,
    now_iso,
    parser_common,
    render_entry,
    resolve_memory_root,
    stable_id,
    update_index,
)


def run() -> None:
    parser = parser_common("Capture long-term memory into local markdown store")
    parser.add_argument("--repo-slug", required=True)
    parser.add_argument("--source", required=True)
    parser.add_argument("--text", required=True)
    args = parser.parse_args()

    root = resolve_memory_root(args.memory_root)
    ensure_memory_dirs(root, args.repo_slug)

    conclusion, constraints, basis = extract_decision(args.text)
    scope = detect_scope(args.text)
    tags = extract_tags(args.text)

    entries = load_entries(root, args.repo_slug)
    dup = find_duplicate(entries, conclusion, scope, None if scope == "global" else args.repo_slug)
    if dup is not None:
        print(json.dumps({
            "status": "deduplicated",
            "id": dup["meta"]["id"],
            "path": str(dup["path"]),
        }, ensure_ascii=False))
        return

    entry_id = stable_id(conclusion)
    meta = {
        "id": entry_id,
        "scope": scope,
        "repo_slug": None if scope == "global" else args.repo_slug,
        "timestamp": now_iso(),
        "confidence": 0.9,
        "tags": tags,
        "source_ref": args.source,
        "status": "active",
    }
    content = render_entry(meta, conclusion, constraints, basis)

    entry_dir = choose_entry_dir(root, scope, args.repo_slug)
    entry_path = entry_dir / f"{entry_id}.md"
    entry_path.write_text(content, encoding="utf-8")
    update_index(root, entry_id, scope, meta["repo_slug"])

    print(json.dumps({
        "status": "created",
        "id": entry_id,
        "path": str(entry_path),
        "scope": scope,
    }, ensure_ascii=False))


if __name__ == "__main__":
    run()
