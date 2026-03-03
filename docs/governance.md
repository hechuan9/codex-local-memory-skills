# Governance

## 写入原则

- 只写入长期有效的决策、约束、偏好。
- 不写入临时讨论和未定方案。
- 每条记录必须包含：`id/scope/timestamp/confidence/tags/source_ref/status`。

## 冲突策略

- 同主题冲突时：`repo` 记忆优先于 `global`。
- 合并任务保留追踪关系：`merged_from`。

## 删除策略

- 默认永久保留。
- 删除采用 tombstone：记录在 `events.log`，检索时屏蔽。
- 不直接物理删除原始 Markdown。
