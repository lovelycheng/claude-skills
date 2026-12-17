---
name: resolving-merge-conflicts
description: "解决 Git 合并冲突"
---

# 解决 Git 合并冲突

用 git status 和 git ls-files -u 枚举冲突，比较 base、ours、theirs 的行为意图。按语义合并，生成文件按项目方式重建。逐文件验证并检查 git diff --check，禁止整仓覆盖。
