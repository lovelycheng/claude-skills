# 可迁移的开发技能

本仓库包含 43 个通用技能和一个独立的 Windows 华为云插件。上游项目索引见 [upstream.json](upstream.json)，其中 39 个名称仅供查找，未锁定版本或复制源码。安装上游技能前请核对项目中的实际目录和许可证。

运行 `python tools/upstream.py` 可以生成上游安装命令清单。它不会执行下载或运行上游代码。先检查每个项目列出的技能名称和版本，再决定是否使用。部分上游目录名称可能已变化。

## 在新机器上使用

在仓库根目录使用 Python 3.10 或更高版本。第一条命令预览，第二条只安装所选技能，第三条安装全部通用技能。默认目录是当前用户的 `.codex/skills`，已有同名目录会跳过。可用 `--dest` 指定另一处技能目录。

```powershell
python tools/install.py
python tools/install.py --apply auto-commit code-review
python tools/install.py --apply
```

需要按原目录结构使用配套脚本和参考资料。重新加载客户端后检查技能列表。部分 Java 技能需要项目自己的测试与覆盖率工具。提交规划使用 Node.js，技术方案图表校验还可能需要 Mermaid 依赖。工具缺失时应明确标注未验证项。

### 迁移范围

保留了 auto-commit、code-review、codebase-memory、design-technical-solution、fix-java-ut、generate-java-ut、improve-java-ut-coverage、implement-spec 和 writing-for-agents 的主要原文与配套资源，调整了可移植路径和技能声明。其余 34 个通用技能为重写的操作指南。没有分发内部系统适配器、账号、样本数据、浏览器会话或企业配置。日志查询、缺陷修改、工单写入和发布均需在授权环境中完成。原有自动化脚本不会随安装器一起恢复。

## 华为云插件

将 [plugins/huawei-cloud](plugins/huawei-cloud) 整个目录作为本地插件使用。保留 plugin.json、skills、templates 和 cloud.py 的相对位置。无需安装插件也可以执行以下命令。

```powershell
python plugins/huawei-cloud/cloud.py init
python plugins/huawei-cloud/cloud.py status
python plugins/huawei-cloud/cloud.py folder
```

1. 使用带 Tk 的 Windows Python。首次运行在本机窗口填写 IAM 所属账号、用户、密码、区域与 CodeArts 项目 ID。后者与 IAM 区域项目名是不同字段。工作项和流水线查询采用 IAM 密码认证，不支持额外的 MFA 或单点登录挑战。请使用获准的最小权限账号。
2. 保存时不联网。登录信息由 Windows DPAPI 按当前用户加密，项目和集群元数据以普通文件存于 `%LOCALAPPDATA%\SkillKit\HuaweiCloud`，同一 Windows 用户下的程序仍可能访问这些数据。不要同步该目录。旧版配置不会被导入或改写。需要更换账号时，关闭相关进程，移走原目录并重新初始化。
3. status 只核对本机结构。folder 打开元数据目录。项目子目录中的 repos.json 和流水线 JSON 可以按 [空模板](plugins/huawei-cloud/templates) 维护，当前支持一个默认项目和一条流水线。targets.tsv 的第二列填本机 kubectl context，第一列使用 default。没有现成的 kubeconfig 时不要运行集群查询。
4. 仅经授权运行以下命令。issues 和 pipeline 会向指定区域的华为云 IAM 请求短期令牌，分别查询第一页工作项数量或最近流水线状态。deployments 与 images 调用已有 kubectl 上下文，分别汇总可用副本不足或不一致的部署、同一镜像名对应多个镜像 ID 的情况。多架构镜像也可能产生不同 ID。插件不创建证书或发起发布。

```powershell
python plugins/huawei-cloud/cloud.py issues
python plugins/huawei-cloud/cloud.py pipeline
python plugins/huawei-cloud/cloud.py deployments
python plugins/huawei-cloud/cloud.py images
```

## 发布前检查

```powershell
python -B tests/test_cloud.py
python tools/check.py
git diff --cached --check
```

测试使用虚构资料和临时目录。检查脚本对照 files.json 核验 Git 暂存文件及常见敏感内容。清单是当前版本快照，不能代替人工审阅。变更时先复核逐文件差异，再更新清单中的 SHA-256（按 LF 换行）。禁止强制添加运行目录、密钥、备份或本地配置。离线包可用 `git clone claude-skills.bundle claude-skills` 恢复。
