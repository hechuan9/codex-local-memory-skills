---
name: memory-retrieve
description: 在每轮对话需要自动回忆历史约束、决策、偏好时使用；优先召回当前仓库记忆并补充全局记忆。
---

# Memory Retrieve

## Overview

从本地记忆库检索与当前 query 相关的记忆，返回 JSON 命中列表。

## When To Use

- 每轮开始自动检索。
- 用户要求“回忆一下之前怎么定的”。
- 输出需要遵循历史约束时。

## Workflow

```bash
python3 skills/memory-retrieve/scripts/retrieve.py --repo-slug <repo> --query <query>
```

默认 `repo` 命中优先于 `global`。
