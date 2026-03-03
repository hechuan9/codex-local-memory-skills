---
id: mem_20260303_100000_abcd1234
scope: global
repo_slug: null
timestamp: 2026-03-03T10:00:00-05:00
confidence: 0.95
tags: [python, error-handling, fail-fast]
source_ref: chat://sample/global-1
status: active
---
## 结论
长期偏好：Python 脚本必须 fail-fast，错误输出完整 traceback。

## 约束
禁止吞错，不在 except 内塞业务逻辑。

## 依据
来自历史协作约束。
