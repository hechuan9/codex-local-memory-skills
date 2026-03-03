---
name: memory-consolidate
description: 在记忆条目出现重复或碎片化时使用；将同主题条目合并为高质量条目并归档旧条目关系。
---

# Memory Consolidate

## Overview

对重复主题条目做聚合，生成新条目，并通过事件日志归档旧条目。

## When To Use

- 同主题条目超过 1 条。
- 记忆检索出现碎片化结果。

## Workflow

```bash
python3 skills/memory-consolidate/scripts/consolidate.py --repo-slug <repo>
python3 skills/memory-consolidate/scripts/consolidate.py --global
```
