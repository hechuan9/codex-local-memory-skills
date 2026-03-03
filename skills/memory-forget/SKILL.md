---
name: memory-forget
description: 在用户要求遗忘历史偏好、删除错误记忆或清理项目记忆时使用；通过 tombstone 软删除，避免直接破坏原始记录。
---

# Memory Forget

## Overview

将目标记忆标记为 tombstone，并在检索阶段排除。

## When To Use

- 用户要求忘记某条记忆。
- 用户要求按标签或仓库批量清理。

## Workflow

```bash
python3 skills/memory-forget/scripts/forget.py --id <memory_id>
python3 skills/memory-forget/scripts/forget.py --tag <tag>
python3 skills/memory-forget/scripts/forget.py --repo-slug <repo> --all
```
