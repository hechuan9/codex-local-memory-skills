---
name: memory-capture
description: 在需要将用户明确决策、长期偏好、硬约束写入本地长期记忆时使用；将文本抽取为结构化 Markdown 记忆并自动去重。
---

# Memory Capture

## Overview

将对话中的长期有效信息写入 `${CODEX_HOME:-~/.codex}/memory`，并保持可追踪、可检索。

## When To Use

- 用户明确说“记住这个”。
- 出现稳定决策（如必须/禁止/偏好/约束）。
- 需要在后续会话复用该信息。

## Workflow

1. 收集 `repo_slug`、`source`、`text`。
2. 调用脚本：

```bash
python3 skills/memory-capture/scripts/capture.py --repo-slug <repo> --source <source> --text <text>
```

3. 检查输出 `status/id/path`。
