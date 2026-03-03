#!/usr/bin/env python3
import json
from pathlib import Path
import sys

SCRIPT_DIR = Path(__file__).resolve().parent
SHARED = SCRIPT_DIR.parents[1] / "_shared" / "scripts"
sys.path.insert(0, str(SHARED))

from memory_store import (  # noqa: E402
    ensure_memory_dirs,
    ignored_ids_from_events,
    is_active_entry,
    load_entries,
    parser_common,
    read_events,
    repo_all_tombstones,
    resolve_memory_root,
    score_entry,
    tag_tombstones,
)


def run() -> None:
    parser = parser_common("Retrieve long-term memory hits as JSON")
    parser.add_argument("--repo-slug", required=True)
    parser.add_argument("--query", required=True)
    parser.add_argument("--top-repo", type=int, default=5)
    parser.add_argument("--top-global", type=int, default=3)
    args = parser.parse_args()

    root = resolve_memory_root(args.memory_root)
    ensure_memory_dirs(root, args.repo_slug)

    events = read_events(root)
    ignored_ids = ignored_ids_from_events(events)
    tomb_tags = tag_tombstones(events)
    tomb_repos = repo_all_tombstones(events)

    entries = load_entries(root, args.repo_slug)
    active = [e for e in entries if is_active_entry(e, ignored_ids, tomb_tags, tomb_repos)]

    repo_hits = []
    global_hits = []
    for e in active:
        scope = e["meta"].get("scope")
        is_repo = scope == "repo" and e["meta"].get("repo_slug") == args.repo_slug
        score = score_entry(e, args.query, is_repo_scope=is_repo)
        if score <= 0:
            continue
        item = {
            "id": e["meta"].get("id"),
            "scope": scope,
            "repo_slug": e["meta"].get("repo_slug"),
            "score": score,
            "timestamp": e["meta"].get("timestamp"),
            "tags": e["meta"].get("tags") or [],
            "title": e["sections"].get("结论", "")[:60],
            "snippet": e["sections"].get("约束", "")[:120],
            "path": str(e["path"]),
        }
        if is_repo:
            repo_hits.append(item)
        elif scope == "global":
            global_hits.append(item)

    repo_hits.sort(key=lambda x: x["score"], reverse=True)
    global_hits.sort(key=lambda x: x["score"], reverse=True)

    out = {
        "query": args.query,
        "repo_slug": args.repo_slug,
        "hits": repo_hits[: args.top_repo] + global_hits[: args.top_global],
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    run()
