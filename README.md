# codex-local-memory-skills

`codex-local-memory-skills` 提供 4 个可直接使用的 Codex skills，基于本地 Markdown 做长期记忆，不依赖 Mem0/MCP 远程服务。

## v1 特性

- 本地存储根：`${CODEX_HOME:-~/.codex}/memory`
- 双层命名空间：`global + repo`
- 4 个核心能力：capture / retrieve / forget / consolidate
- 永久保留 + tombstone 遗忘（不硬删原文）

## 仓库结构

```text
skills/
  memory-capture/
  memory-retrieve/
  memory-forget/
  memory-consolidate/
  _shared/scripts/memory_store.py
examples/sample_memory/
docs/
```

## 快速开始

1. 准备 Python 3.11+
2. 设置可选环境变量：`export CODEX_HOME=$HOME/.codex`
3. 运行 capture：

```bash
python3 skills/memory-capture/scripts/capture.py \
  --repo-slug demo-repo \
  --source "chat://local/demo-1" \
  --text "决定：仓库内统一使用Python 3.11以上，必须保留完整错误堆栈。"
```

4. 运行 retrieve：

```bash
python3 skills/memory-retrieve/scripts/retrieve.py \
  --repo-slug demo-repo \
  --query "错误处理规则"
```

## CLI 概览

- `capture.py --repo-slug --source --text`
- `retrieve.py --repo-slug --query --top-repo 5 --top-global 3`
- `forget.py --id` 或 `--tag` 或 `--repo-slug --all`
- `consolidate.py --repo-slug` 或 `--global`

## 手工验证清单

```bash
python3 skills/memory-capture/scripts/capture.py --help
python3 skills/memory-retrieve/scripts/retrieve.py --help
python3 skills/memory-forget/scripts/forget.py --help
python3 skills/memory-consolidate/scripts/consolidate.py --help
```

## 文档

- [安装指南](docs/installation.md)
- [使用指南](docs/usage.md)
- [治理规范](docs/governance.md)

## 发布

- 版本：`v0.1.0`
- 许可：MIT
