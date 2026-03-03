#!/usr/bin/env python3
import argparse
import datetime as dt
import hashlib
import json
import os
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any


def resolve_memory_root(explicit_root: str | None = None) -> Path:
    if explicit_root:
        return Path(explicit_root).expanduser().resolve()
    codex_home = os.environ.get("CODEX_HOME")
    if codex_home:
        return Path(codex_home).expanduser().resolve() / "memory"
    return Path.home() / ".codex" / "memory"


def ensure_memory_dirs(root: Path, repo_slug: str | None = None) -> None:
    (root / "global").mkdir(parents=True, exist_ok=True)
    (root / "repos").mkdir(parents=True, exist_ok=True)
    if repo_slug:
        (root / "repos" / repo_slug).mkdir(parents=True, exist_ok=True)
    index = root / "index.md"
    if not index.exists():
        index.write_text("# Memory Index\n\n", encoding="utf-8")
    events = root / "events.log"
    if not events.exists():
        events.write_text("", encoding="utf-8")


def now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).astimezone().isoformat(timespec="seconds")


_DECISION_PATTERNS = [
    "必须", "禁止", "偏好", "约束", "决定", "规则", "向后兼容", "fail-fast",
    "must", "never", "always", "prefer", "constraint", "decision", "rule",
]

_TAG_KEYWORDS = {
    "python": ["python"],
    "error-handling": ["error", "traceback", "异常", "错误"],
    "compatibility": ["兼容", "backward", "api"],
    "security": ["安全", "security"],
    "performance": ["性能", "performance"],
    "testing": ["测试", "test", "tdd"],
    "architecture": ["架构", "architecture", "design"],
}


def tokenize(text: str) -> list[str]:
    lowered = text.lower()
    words = re.split(r"[^a-z0-9\u4e00-\u9fff]+", lowered)
    return [w for w in words if w]


def normalized_text(text: str) -> str:
    return " ".join(tokenize(text))


def extract_decision(text: str) -> tuple[str, str, str]:
    raw = text.strip()
    if not raw:
        raise ValueError("--text 不能为空")
    parts = re.split(r"[。！？!?\n]+", raw)
    candidates = [p.strip() for p in parts if p.strip()]
    selected = []
    for c in candidates:
        cl = c.lower()
        if any(k in c or k in cl for k in _DECISION_PATTERNS):
            selected.append(c)
    if not selected:
        selected = [candidates[0]]

    conclusion = "；".join(selected[:2])
    constraints = "仅允许单一实现并保持向后兼容。"
    basis = "来自会话决策抽取。"
    return conclusion, constraints, basis


def detect_scope(text: str) -> str:
    t = text.lower()
    markers = ["全局", "长期", "个人偏好", "global", "always"]
    if any(m in text or m in t for m in markers):
        return "global"
    return "repo"


def extract_tags(text: str) -> list[str]:
    low = text.lower()
    out: list[str] = []
    for tag, keys in _TAG_KEYWORDS.items():
        for k in keys:
            if k in low or k in text:
                out.append(tag)
                break
    if not out:
        out.append("general")
    return sorted(set(out))


def stable_id(conclusion: str) -> str:
    ts = dt.datetime.now().strftime("%Y%m%d_%H%M%S")
    digest = hashlib.sha256(normalized_text(conclusion).encode("utf-8")).hexdigest()[:8]
    return f"mem_{ts}_{digest}"


def parse_frontmatter(content: str) -> tuple[dict[str, Any], str]:
    if not content.startswith("---\n"):
        raise ValueError("无效条目：缺少 frontmatter")
    end = content.find("\n---\n", 4)
    if end == -1:
        raise ValueError("无效条目：frontmatter 未闭合")
    block = content[4:end]
    body = content[end + 5 :]
    meta: dict[str, Any] = {}
    for line in block.splitlines():
        if not line.strip() or ":" not in line:
            continue
        key, raw = line.split(":", 1)
        key = key.strip()
        value = raw.strip()
        if value == "null":
            meta[key] = None
        elif value.startswith("[") and value.endswith("]"):
            inner = value[1:-1].strip()
            if inner:
                meta[key] = [x.strip() for x in inner.split(",")]
            else:
                meta[key] = []
        elif re.fullmatch(r"[0-9]+(\.[0-9]+)?", value):
            meta[key] = float(value)
        else:
            meta[key] = value
    return meta, body


def render_frontmatter(meta: dict[str, Any]) -> str:
    ordered_keys = [
        "id", "scope", "repo_slug", "timestamp", "confidence", "tags", "source_ref", "status", "merged_from",
    ]
    lines = ["---"]
    for k in ordered_keys:
        if k not in meta:
            continue
        v = meta[k]
        if isinstance(v, list):
            lines.append(f"{k}: [{', '.join(str(x) for x in v)}]")
        elif v is None:
            lines.append(f"{k}: null")
        else:
            lines.append(f"{k}: {v}")
    lines.append("---")
    return "\n".join(lines)


def render_entry(meta: dict[str, Any], conclusion: str, constraints: str, basis: str) -> str:
    fm = render_frontmatter(meta)
    return (
        f"{fm}\n"
        f"## 结论\n{conclusion}\n\n"
        f"## 约束\n{constraints}\n\n"
        f"## 依据\n{basis}\n"
    )


def entry_body_sections(body: str) -> dict[str, str]:
    out: dict[str, str] = {"结论": "", "约束": "", "依据": ""}
    current = None
    for line in body.splitlines():
        if line.startswith("## "):
            name = line[3:].strip()
            current = name if name in out else None
            continue
        if current:
            out[current] += (line + "\n")
    return {k: v.strip() for k, v in out.items()}


def list_entry_files(root: Path, repo_slug: str | None = None) -> list[Path]:
    files: list[Path] = []
    g = root / "global"
    if g.exists():
        files.extend(sorted(g.glob("*.md")))
    if repo_slug:
        r = root / "repos" / repo_slug
        if r.exists():
            files.extend(sorted(r.glob("*.md")))
    else:
        repos_root = root / "repos"
        if repos_root.exists():
            for repo_dir in sorted(p for p in repos_root.iterdir() if p.is_dir()):
                files.extend(sorted(repo_dir.glob("*.md")))
    return files


def load_entries(root: Path, repo_slug: str | None = None) -> list[dict[str, Any]]:
    entries: list[dict[str, Any]] = []
    for path in list_entry_files(root, repo_slug):
        content = path.read_text(encoding="utf-8")
        meta, body = parse_frontmatter(content)
        sections = entry_body_sections(body)
        entries.append({"path": path, "meta": meta, "sections": sections})
    return entries


def event_log_path(root: Path) -> Path:
    return root / "events.log"


def append_event(root: Path, payload: dict[str, Any]) -> None:
    payload = dict(payload)
    payload["timestamp"] = now_iso()
    with event_log_path(root).open("a", encoding="utf-8") as f:
        f.write(json.dumps(payload, ensure_ascii=False) + "\n")


def read_events(root: Path) -> list[dict[str, Any]]:
    p = event_log_path(root)
    if not p.exists():
        return []
    out: list[dict[str, Any]] = []
    for line in p.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        out.append(json.loads(line))
    return out


def ignored_ids_from_events(events: list[dict[str, Any]]) -> set[str]:
    ignored: set[str] = set()
    for ev in events:
        t = ev.get("type")
        if t == "tombstone-id":
            ignored.add(str(ev["id"]))
        if t == "archive-ids":
            ignored.update(ev.get("ids", []))
    return ignored


def tag_tombstones(events: list[dict[str, Any]]) -> list[str]:
    return [str(ev["tag"]) for ev in events if ev.get("type") == "tombstone-tag"]


def repo_all_tombstones(events: list[dict[str, Any]]) -> set[str]:
    return {str(ev["repo_slug"]) for ev in events if ev.get("type") == "tombstone-repo-all"}


def is_active_entry(entry: dict[str, Any], ignored_ids: set[str], tomb_tags: list[str], tomb_repos: set[str]) -> bool:
    meta = entry["meta"]
    if meta.get("status") != "active":
        return False
    eid = str(meta.get("id", ""))
    if eid in ignored_ids:
        return False
    repo_slug = meta.get("repo_slug")
    if repo_slug and str(repo_slug) in tomb_repos:
        return False
    etags = set(meta.get("tags") or [])
    if etags.intersection(tomb_tags):
        return False
    return True


def update_index(root: Path, entry_id: str, scope: str, repo_slug: str | None) -> None:
    index = root / "index.md"
    line = f"- {dt.date.today().isoformat()} {scope}"
    if repo_slug:
        line += f"/{repo_slug}"
    line += f" {entry_id}\n"
    with index.open("a", encoding="utf-8") as f:
        f.write(line)


def choose_entry_dir(root: Path, scope: str, repo_slug: str) -> Path:
    if scope == "global":
        return root / "global"
    return root / "repos" / repo_slug


def find_duplicate(entries: list[dict[str, Any]], conclusion: str, scope: str, repo_slug: str | None) -> dict[str, Any] | None:
    target_norm = normalized_text(conclusion)
    for e in entries:
        meta = e["meta"]
        if meta.get("status") != "active":
            continue
        if meta.get("scope") != scope:
            continue
        if scope == "repo" and meta.get("repo_slug") != repo_slug:
            continue
        existing = normalized_text(e["sections"].get("结论", ""))
        if existing == target_norm:
            return e
    return None


def score_entry(entry: dict[str, Any], query: str, is_repo_scope: bool) -> float:
    q = set(tokenize(query))
    text = " ".join([
        entry["sections"].get("结论", ""),
        entry["sections"].get("约束", ""),
        " ".join(entry["meta"].get("tags") or []),
    ])
    t = set(tokenize(text))
    if not q:
        return 0.0
    overlap = len(q.intersection(t)) / len(q)
    boost = 0.1 if is_repo_scope else 0.0
    confidence = float(entry["meta"].get("confidence", 0.0)) * 0.2
    return round(overlap + boost + confidence, 6)


def parser_common(description: str) -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--memory-root", default=None, help="显式 memory 根目录，默认从 CODEX_HOME 推导")
    return parser


def fatal(msg: str) -> None:
    raise RuntimeError(msg)


def main_guard(fn):
    try:
        fn()
    except Exception:
        # Fail hard with full traceback
        raise
