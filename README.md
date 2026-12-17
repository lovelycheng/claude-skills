# claude-skills

我在后端开发中使用的一组 Agent 技能，主要涉及代码审查、Java 测试和提交前检查。大部分技能是给 Agent 的操作说明。能直接运行的脚本及其依赖列在下面。

| 目录 | 内容 | 依赖 |
| --- | --- | --- |
| [auto-commit](skills/auto-commit) | 分析 Git 差异，生成提交分组建议 | Git、Node.js |
| [design-technical-solution](skills/design-technical-solution) | 技术方案模板、Mermaid 代码块检查与语法校验 | Python、Node.js，语法校验需 Mermaid |
| [其他技能](skills) | 代码审查、单元测试、故障排查等工作步骤 | 依赖当前项目提供的工具和权限 |
| [huawei-cloud](plugins/huawei-cloud) | 本机初始化、CodeArts 只读查询、CCE 部署统计 | Windows、Python 3.10+，集群查询另需 kubectl |

## 安装普通技能

在仓库根目录运行。第一条只预览，第二条安装到 Claude Code 用户目录。省略 `--dest` 时默认安装到当前用户的 `.codex/skills`。

```powershell
python tools/install.py --dest "$HOME/.claude/skills" auto-commit code-review
python tools/install.py --dest "$HOME/.claude/skills" --apply auto-commit code-review
```

安装器跳过已有目录。安装 `code-review` 时会一并安装它引用的 `to-business-scenarios`。不指定名称时选择全部普通技能。部分技能经过简化，例如日志查询只保留排查步骤，不包含内部平台的连接配置和访问脚本。

[upstream.json](upstream.json) 单独记录第三方技能的来源，未锁定版本。`python tools/upstream.py` 只打印候选安装命令，使用前需核对上游目录及许可证。

## 从页面发现业务功能

[use-case-discovery](skills/use-case-discovery/SKILL.md) 从 App 截图、HTML 原型或现行页面开始，先列出操作和状态，再按需核对前端事件、接口、后端实现及规则。只有截图时，记录的是候选操作，不能证明功能已经实现。

```powershell
python tools/install.py --dest "$HOME/.claude/skills" --apply use-case-discovery
```

在 Claude Code 中手动调用。将路径换成本地原型或已脱敏的截图。

```text
/use-case-discovery inventory ./prototypes/rooms.html
```

之后按需调用 `map`、`analyze` 和 `review`。要跨会话继续，指定可写的输出目录，下一次用 `resume` 读取断点。详见[记录格式](skills/use-case-discovery/OUTPUT-CONTRACT.md)和[人工回归用例](skills/use-case-discovery/EVAL-CASES.md)。

## 从现有代码梳理领域模型

[domain-model-discovery](skills/domain-model-discovery/SKILL.md) 用来核对开发中容易混用的业务概念。它从一次具体操作追到规则判定、状态写入和异步处理，再把实现翻译成便于团队讨论的说法。

```powershell
python tools/install.py --dest "$HOME/.claude/skills" --apply domain-model-discovery
```

```text
/domain-model-discovery 从取消预约开始，查清“已取消”和“已释放”是不是一回事
```

输出分为实现证据、建议用语和未决问题。已有的团队约定需注明出处，不能根据代码推断出团队共识。见[讨论稿示例](skills/domain-model-discovery/references/review.md)。该技能依赖宿主读取项目源码，不附带自动扫描器。

## 安装华为云插件

下面的命令只安装华为云插件。访问私有仓库需要本机 Git 已具备读取权限。

```powershell
claude plugin marketplace add https://github.com/lovelycheng/claude-skills.git
claude plugin install huawei-cloud@lovelycheng
```

已有本地副本时，可在仓库根目录用 `claude plugin marketplace add "$((Get-Location).Path)"` 代替第一条命令。重新打开 Claude Code，运行 `/huawei-cloud:huawei-init`。详见[配置与命令](plugins/huawei-cloud/README.md)。

## 本地检查

```powershell
python -B -m unittest discover -s tests -v
python tools/check.py
git diff --cached --check
```

插件测试使用临时目录和模拟响应，不验证真实云账号与网络连通性。`tools/check.py` 比较 Git 暂存区与 `files.json` 的文件清单和 SHA-256（统一为 LF 换行），同时检查部分敏感信息格式。更新清单前请先审阅差异，避免把本机配置和凭据提交到仓库。
