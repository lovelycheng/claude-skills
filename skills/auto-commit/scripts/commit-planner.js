#!/usr/bin/env node
/**
 * commit-planner.js — auto-commit 确定性逻辑脚本
 *
 * 自动完成：Issue ID 提取、diff stats、冲突检测、行数分组
 * 输出 JSON commit plan，Claude 只需写 message + 微调分组
 *
 * 用法:
 *   node commit-planner.js                # 工作区改动（staged + unstaged）
 *   node commit-planner.js --staged       # 仅暂存区
 *   node commit-planner.js --base <ref>   # 对比指定基准
 */

const { execFileSync } = require("child_process");
const fs = require("fs");

// ═══════ 配置 ═══════

const MAX_LINES = 2000;
const ISSUE_DIGIT_MIN = 6;

// ═══════ 工具函数 ═══════

function run(cmd, args) {
  // 某些受限环境下子进程管道偶发 EPERM，重试一次提高健壮性
  for (let attempt = 0; attempt < 2; attempt++) {
    try {
      return execFileSync(cmd, args || [], { encoding: "utf-8", maxBuffer: 10 * 1024 * 1024, stdio: ["pipe", "pipe", "pipe"] }).trim();
    } catch (e) {
      if (attempt === 1 || (e && e.code !== "EPERM")) return "";
    }
  }
  return "";
}

// ═══════ Issue ID 提取 ═══════

function extractIssueId() {
  // 1. 分支名
  const branch = run("git", ["branch", "--show-current"]);
  const branchDigits = branch.match(/\d{6,}/);
  if (branchDigits) return { id: branchDigits[0], source: "branch" };

  // 2. 最近 commit 历史
  const log = run("git", ["log", "--oneline", "-10"]);
  const logMatch = log.match(/#(\d{6,})/);
  if (logMatch) return { id: logMatch[1], source: "history" };

  return { id: null, source: "none" };
}

// ═══════ Diff Stats ═══════

function collectDiffStats(mode, baseRef) {
  if (mode === "staged") {
    return parseNumstat(run("git", ["diff", "--cached", "--numstat"]));
  }
  if (baseRef) {
    return parseNumstat(run("git", ["diff", baseRef, "--numstat"]));
  }
  // staged + unstaged，去重
  const unstaged = run("git", ["diff", "--numstat"]);
  const staged = run("git", ["diff", "--cached", "--numstat"]);
  const files = {};
  for (const line of (unstaged + "\n" + staged).split("\n")) {
    if (!line.trim()) continue;
    const [add, del, path] = line.split("\t");
    if (!path) continue;
    const a = add === "-" ? 0 : parseInt(add, 10);
    const d = del === "-" ? 0 : parseInt(del, 10);
    if (!files[path] || (a + d) > (files[path].additions + files[path].deletions)) {
      files[path] = { path, additions: a, deletions: d };
    }
  }
  return Object.values(files);
}

function parseNumstat(output) {
  const files = [];
  for (const line of output.split("\n")) {
    if (!line.trim()) continue;
    const [add, del, path] = line.split("\t");
    if (!path) continue;
    files.push({
      path,
      additions: add === "-" ? 0 : parseInt(add, 10),
      deletions: del === "-" ? 0 : parseInt(del, 10),
    });
  }
  return files;
}

// ═══════ 冲突检测 ═══════

function detectConflicts() {
  const output = run("git", ["diff", "--check"]);
  if (!output) return [];
  return output.split("\n").filter(l => l.includes("conflict")).map(l => l.trim());
}

function detectUntracked() {
  // -z：NUL 分隔且不对非 ASCII 路径转义（避免中文文件名变成 \350\256... 八进制转义）
  const output = run("git", ["ls-files", "--others", "--exclude-standard", "-z"]);
  if (!output) return [];
  return output.split("\0").filter(Boolean);
}

/**
 * 统计 untracked 文件行数（新增行数 = 文件总行数）
 * 二进制/不可读文件行数记 0 并标记 binary
 */
function statUntrackedFiles(paths) {
  const files = [];
  for (const p of paths) {
    try {
      const buf = fs.readFileSync(p);
      // 二进制探测：前 8000 字节含 NUL 即视为二进制
      const probe = buf.subarray(0, Math.min(buf.length, 8000));
      if (probe.includes(0)) {
        files.push({ path: p, additions: 0, deletions: 0, source: "untracked", binary: true });
        continue;
      }
      const content = buf.toString("utf-8");
      const lines = content.length === 0 ? 0
        : (content.match(/\n/g) || []).length + (content.endsWith("\n") ? 0 : 1);
      files.push({ path: p, additions: lines, deletions: 0, source: "untracked" });
    } catch {
      files.push({ path: p, additions: 0, deletions: 0, source: "untracked", binary: true });
    }
  }
  return files;
}

function detectDeleted(mode, baseRef) {
  let output;
  if (mode === "staged") {
    output = run("git", ["diff", "--cached", "--name-only", "--diff-filter=D"]);
  } else if (baseRef) {
    output = run("git", ["diff", baseRef, "--name-only", "--diff-filter=D"]);
  } else {
    output = run("git", ["diff", "--name-only", "--diff-filter=D"]);
  }
  if (!output) return [];
  return output.split("\n").filter(Boolean);
}

function detectRenames(mode, baseRef) {
  let output;
  if (mode === "staged") {
    output = run("git", ["diff", "--cached", "--name-status", "--diff-filter=R"]);
  } else if (baseRef) {
    output = run("git", ["diff", baseRef, "--name-status", "--diff-filter=R"]);
  } else {
    output = run("git", ["diff", "--name-status", "--diff-filter=R"]);
  }
  if (!output) return [];
  return output.split("\n").filter(Boolean).map(line => {
    const parts = line.split("\t");
    return { from: parts[1], to: parts[2] };
  });
}

// ═══════ 分组算法 ═══════

function groupFiles(files) {
  // 先按目录前缀分桶
  const buckets = {};
  for (const f of files) {
    const dir = f.path.split("/").slice(0, -1).join("/") || ".";
    (buckets[dir] = buckets[dir] || []).push(f);
  }

  const groups = [];
  let currentGroup = { files: [], total_lines: 0 };

  function flushGroup() {
    if (currentGroup.files.length > 0) {
      groups.push({
        index: groups.length + 1,
        files: [...currentGroup.files],
        total_lines: currentGroup.total_lines,
      });
      currentGroup = { files: [], total_lines: 0 };
    }
  }

  // 按目录排序，同目录文件放一起
  const sortedDirs = Object.keys(buckets).sort();
  for (const dir of sortedDirs) {
    for (const f of buckets[dir]) {
      const lines = f.additions + f.deletions;

      // 单文件超过阈值，单独一组
      if (lines > MAX_LINES) {
        flushGroup();
        groups.push({
          index: groups.length + 1,
          files: [{ ...f }],
          total_lines: lines,
        });
        continue;
      }

      // 加入当前组会超限 → 换新组
      if (currentGroup.total_lines + lines > MAX_LINES) {
        flushGroup();
      }

      currentGroup.files.push({ ...f });
      currentGroup.total_lines += lines;
    }
  }

  flushGroup();
  return groups;
}

// ═══════ 主逻辑 ═══════

function main() {
  const args = process.argv.slice(2);
  let mode = "default";
  let baseRef = null;

  for (let i = 0; i < args.length; i++) {
    if (args[i] === "--staged") mode = "staged";
    else if (args[i] === "--base" && args[i + 1]) baseRef = args[++i];
  }

  // 检查是否在 git 仓库
  const isGit = run("git", ["rev-parse", "--is-inside-work-tree"]);
  if (isGit !== "true") {
    console.error("[错误] 当前目录不是 git 仓库");
    process.exit(1);
  }

  // 检查是否有冲突
  const conflicts = detectConflicts();
  if (conflicts.length > 0) {
    console.log(JSON.stringify({
      error: "conflicts_detected",
      conflicts,
      message: "存在未解决的冲突，请先解决冲突后再提交",
    }, null, 2));
    process.exit(1);
  }

  // 收集 diff stats（已跟踪文件）
  const trackedFiles = collectDiffStats(mode, baseRef);

  // 未跟踪文件：统计行数并参与分组（source="untracked" 供 Claude 识别过滤垃圾文件）
  const untracked = detectUntracked();
  const untrackedFiles = statUntrackedFiles(untracked);
  const files = trackedFiles.concat(untrackedFiles);

  if (files.length === 0) {
    console.log(JSON.stringify({
      error: "no_changes",
      message: "工作区干净，没有可提交的改动",
    }, null, 2));
    process.exit(0);
  }

  // Issue ID
  const issue = extractIssueId();

  const deleted = detectDeleted(mode, baseRef);
  const renames = detectRenames(mode, baseRef);

  // 分组
  const groups = groupFiles(files);

  // 统计
  const totalFiles = files.length;
  const totalLines = files.reduce((sum, f) => sum + f.additions + f.deletions, 0);

  const plan = {
    issue_id: issue.id,
    issue_source: issue.source,
    branch: run("git", ["branch", "--show-current"]),
    mode: mode === "staged" ? "staged" : (baseRef ? `base:${baseRef}` : "working_tree"),
    conflicts: [],
    untracked: untracked.length > 0 ? untracked : undefined,
    deleted: deleted.length > 0 ? deleted : undefined,
    renames: renames.length > 0 ? renames : undefined,
    groups,
    total_files: totalFiles,
    total_lines: totalLines,
  };

  console.log(JSON.stringify(plan, null, 2));
}

main();
