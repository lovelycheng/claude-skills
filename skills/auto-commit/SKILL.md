---
name: auto-commit
description: >-
  自动提交代码。当用户说"帮我提交代码"、"commit 一下"、"提交这个改动"、"提交代码"、"auto commit"时触发。
  提交前盘点同一需求涉及的全部仓库和 worktree，将相关未提交改动及已有提交完整汇入各仓目标功能分支。
  默认以 Dry-Run 模式生成整合与 Commit 计划，用户确认后执行。自动分析改动、生成符合远端校验规范的 commit message
  （含华为云 issue ID）、控制单次提交不超过 2000 行（单文件自身超过 2000 行除外），智能分组文件进行多次提交。
---

# Auto Commit

## 工作流

1. **先盘点完整需求范围与全部 worktree**，不能直接在当前目录运行 planner 后就提交：
   - 从当前任务、交接文档、实施记录和上下文找出本需求涉及的仓库、原工作目录及 worktree。多仓工作区须逐个内层仓库处理，根仓状态不能代表子仓；不预先限定仓库数量。
   - 每个相关仓库执行 `git worktree list --porcelain`，枚举其全部 worktree，包括原检出目录。逐个记录绝对路径、分支、HEAD、staged/unstaged/untracked 状态，以及尚未进入目标功能分支的相关提交。worktree 干净不代表成果已经汇入目标分支。
   - 根据实际需求和差异判定归属；不能只按分支名、issue ID 或文件名过滤。原目录的分支可能以另一个 issue 命名，但仍保存本需求的实现。无关任务的 worktree 标明排除原因，不把它们一起合入。
   - 确定每个仓库对应的**目标功能分支及其工作目录**。用户已指定的分支沿用，不使用 `origin/release` / `origin/sit` 等 upstream 代替目标功能分支。不清楚且无法从已有上下文确定时才问；若需新建分支，按用户及仓库命名约定执行。

2. **逐 worktree 运行 commit-planner.js** 获取确定性分析结果，并补充已有提交的整合计划：
   ```bash
   # 分别在每个相关 worktree 的根目录执行
   node <skill-dir>/scripts/commit-planner.js          # 该 worktree 的改动
   node <skill-dir>/scripts/commit-planner.js --staged # 该 worktree 的暂存区
   node <skill-dir>/scripts/commit-planner.js --base <ref> # 该 worktree 对比指定基准
   ```
   **脚本只分析当前工作目录，不会枚举其他 worktree，也不会合并分支。** 单次 JSON plan 不能当作完整需求计划；`--base` 也不替代检查已有提交。对比来源分支与目标分支的历史及实际 diff，识别已经合入、等价 cherry-pick 和仍缺失的实现。

3. **解读各 JSON plan 与跨 worktree 差异**：
   - **补全整合范围**：覆盖所有相关 worktree 的未提交改动和未汇入提交。按功能列出来源、去向和前置依赖；不能只提交最后一个 worktree 的成果。
   - **调分组**：按业务语义合并/拆分脚本生成的分组（脚本按目录+行数分组，Claude 按功能聚合）。
     untracked 新文件也会统计行数并参与分组（带 `source: "untracked"` 标记）；
     **垃圾/敏感文件必须剔除出提交**（`.env`、密钥证书、`.java-backend-review/`、`*.stackdump`、
     `sg-hook-*`、`logs/`、IDE 配置等，详见工作区 AGENTS.md 禁止提交清单），但剔除前要逐个人工确认。
   - **写 message**：为每个分组生成 commit message

4. **Dry-Run 展示完整整合与提交计划**，在任何提交、merge、cherry-pick 或补丁应用之前提供：
   - 每仓目标分支与目标工作目录。
   - 每个来源 worktree 的相关改动/提交、纳入或排除原因、拟采用的整合动作。
   - 按业务能力列出落点，例如前端编辑/预览、后端编辑/发布、同步/重试/下载、integration 转发；实际范围以本需求为准，不能把此例当固定仓库清单。
   - commit 分组、message、必要的组合验证及尚未解决的问题。
   已有授权覆盖执行时直接继续；否则默认等用户确认。用户说“直接提交”时跳过确认，但不能跳过盘点、整合和最终完整性检查。

5. **完整汇入各仓目标功能分支**，具体操作遵循下方“worktree 整合规则”。相关未提交工作先形成范围明确的提交，再整合；来源已经有提交的直接评估并整合，不为每个 worktree 重复制造相同提交。逐步处理依赖和冲突，保留他人的改动与暂存状态。

6. **在目标分支检查整合完整性后才宣布提交完成**：
   - 再次检查来源 worktree 的 HEAD、status 与相关差异；执行期间有新改动时重新判断是否属于本次范围，不能沿用旧快照默默漏掉。
   - 每条相关来源提交/改动都须有目标提交或明确的等价整合依据。可用 merge-base 祖先检查、`git log --cherry-pick`、patch-id 与实际 diff 辅助，但最终需确认目标功能分支保留各功能所需的最终内容；仅 SHA 可达不能证明后续没有被覆盖。
   - 在整合后的目标代码上执行适当的编译/测试/页面或跨服务契约检查。来源 worktree 的旧测试记录不能冒充组合版本验证；验证无法执行时写明限制。
   - 回报每仓目标分支、最终 HEAD、本轮提交、各来源 worktree 的整合对应关系和残留项。有相关成果尚未汇入时标“提交/整合未完成”，不能只因当前 worktree 干净就说完成。

7. **提醒 push**：在整合完成的每个仓库显式使用 `git push origin <目标功能分支>`。提交授权不自动包含 push 授权；不要因为 upstream 指向 release/sit 而直接无参数 push。

## Worktree 整合规则

- “所有 worktree”指**本需求相关的全部成果来源**，不是机器上所有任务。用户明确限定只提交某些文件、暂存区或某个 worktree 时遵循限定，列明本需求其余成果尚未整合；`--staged` 本身不能被用作静默缩小需求范围的理由。
- 来源分支只含本需求工作、基线合适时可 merge；混有无关提交时选择相关提交 cherry-pick，或将可分离的相关改动应用到目标版本。不能为了带入本需求未提交改动而顺带合入来源分支全部历史。
- 来源存在混合 dirty 或混合暂存内容时，只提交本需求的明确文件/片段。无法安全分离时保留现场并报告具体未完成项；不得整仓 stash、reset、clean 或覆盖别人改动来凑出干净状态。
- 同一文件在多个 worktree 修改时，按业务语义整合各项必要改动，逐处解决冲突。不能以最后复制的文件覆盖前一个 worktree 已完成的功能；例如同步入口改动不能覆盖编辑字段开放和预览修复。
- 目标功能分支已被其他 worktree 检出时，进入那个工作目录整合；不强制切换或绕开 Git 的 worktree 分支保护。目标目录 dirty 时先识别归属，不自动清空。
- 完整交付不要求每个 worktree 都新增一个 commit：无关或已整合的 worktree 可无动作，但必须有盘点结论。默认保留 worktree，不自动删除、归档或清掉来源文件；用户要求移动/清理时另按明确范围处理。

## Commit Message 格式（华为云远端校验）

远端 pre-receive hook 正则: `^close|fix|resolve #\d{9} .*|^(?i)merge+|^retrieve:[0-9]+`

正则实际语义（按 alternation 拆分）：
- `^close` —— 以 close 开头
- `fix` —— **包含 "fix" 字样即可**（不要求开头）
- `resolve #\d{9} .*` —— 包含 `resolve #<9位数字> `
- `^(?i)merge+` / `^retrieve:[0-9]+` —— merge / retrieve 提交

```
fix #<issue-id> <中文描述>     ← 默认格式，最稳妥

可选前缀: fix（默认/优先）/ close / resolve
⚠️ feat / refactor / docs / test / chore / perf / ci 等 conventional commits
   前缀会被远端 hook 拒绝（除非 message 中恰好含 "fix" 字样）——不要使用。
issue-id: 从 plan.issue_id 获取（来源: plan.issue_source）
中文描述: ≥ 8 个中文字符，描述改动是什么/为什么，不要描述怎么做
```

**push 被 hook 拒绝的恢复**：commit 尚未推送成功时，用 `git reset --soft <上一个合法commit>`
回退后按规范 message 重新提交（改写未推送历史，不需要 amend/force push）。

## 禁止使用的描述

修复问题、修改代码、更新逻辑、优化功能、修复bug、修改bug、update、fix bug

## Claude 决策指南

**调分组时机**：
- 同一功能的 controller + service + mapper 应在同一 commit（即使跨目录）
- 修复类 vs 新增功能 vs 重构 → 不同 commit
- rename/delete 文件必须和相关修改同 commit

**Issue ID**：
- `plan.issue_id` 为 null → 询问用户
- 同一 issue 的所有 commit 使用相同 ID

**禁止**：`git add -A`、`git add .`、force push、amend

**模式**：默认 Dry-Run，用户说"直接提交"时跳过确认。
