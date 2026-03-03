# Installation

## 先决条件

- Python 3.11+
- 可写目录：`${CODEX_HOME:-~/.codex}`

## 安装方式

1. 克隆仓库。
2. 将 `skills/memory-*` 目录按你的 Codex 技能机制接入。
3. 可选配置：

```bash
export CODEX_HOME="$HOME/.codex"
```

## 路径约定

- 根目录：`${CODEX_HOME:-~/.codex}/memory`
- 全局：`global/*.md`
- 仓库：`repos/<repo_slug>/*.md`
- 索引：`index.md`
- 事件日志：`events.log`
