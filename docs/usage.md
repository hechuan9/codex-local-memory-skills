# Usage

## 1. 写入记忆

```bash
python3 skills/memory-capture/scripts/capture.py \
  --repo-slug demo-repo \
  --source "chat://session/1" \
  --text "决定：接口参数必须向后兼容，禁止备用路径。"
```

## 2. 检索记忆

```bash
python3 skills/memory-retrieve/scripts/retrieve.py \
  --repo-slug demo-repo \
  --query "向后兼容"
```

## 3. 遗忘记忆

按 ID：

```bash
python3 skills/memory-forget/scripts/forget.py --id mem_xxx
```

按标签：

```bash
python3 skills/memory-forget/scripts/forget.py --tag compatibility
```

按仓库全部：

```bash
python3 skills/memory-forget/scripts/forget.py --repo-slug demo-repo --all
```

## 4. 合并重复记忆

```bash
python3 skills/memory-consolidate/scripts/consolidate.py --repo-slug demo-repo
```
