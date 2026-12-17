# Huawei Cloud

| Claude Code 命令 | 实际行为 |
| --- | --- |
| `/huawei-cloud:huawei-init` | 打开本地配置窗口，检查配置是否可读 |
| `/huawei-cloud:auto-hw-cloud-task` | 查询工作项数量，根据提供的需求拆分任务，不创建工单 |
| `/huawei-cloud:create-mr` | 整理分支差异和合并请求说明，需手动提交 |
| `/huawei-cloud:publish-pipeline` | 查询最近一次流水线状态，不触发发布 |
| `/huawei-cloud:cce-cluster-query` | 通过本机 kubectl 汇总部署副本状态 |

## 在仓库根目录运行

也可以跳过 Claude Code，直接调用脚本。

```powershell
python plugins/huawei-cloud/cloud.py init
python plugins/huawei-cloud/cloud.py status
python plugins/huawei-cloud/cloud.py folder
```

1. 使用带 Tk 的 Windows Python。首次运行在本机窗口填写 IAM 所属账号、用户、密码、区域与 CodeArts 项目 ID。后者与 IAM 区域项目名是不同字段。工作项和流水线查询采用 IAM 密码认证，不支持额外的 MFA 或单点登录挑战。请使用获准的最小权限账号。
2. 保存时不联网。登录信息由 Windows DPAPI 按当前用户加密，项目和集群元数据以普通文件存于 `%LOCALAPPDATA%\SkillKit\HuaweiCloud`，同一 Windows 用户下的程序仍可能访问这些数据。不要同步该目录。旧版配置不会被导入或改写。需要更换账号时，关闭相关进程，移走原目录并重新初始化。
3. status 只核对本机结构。folder 打开元数据目录。项目子目录中的 repos.json 和流水线 JSON 可以按 [空模板](templates) 维护，当前支持一个默认项目和一条流水线。targets.tsv 的第二列填本机 kubectl context，第一列使用 default。没有现成的 kubeconfig 时不要运行集群查询。
4. 仅经授权运行以下命令。issues 和 pipeline 会向指定区域的华为云 IAM 请求短期令牌，分别查询第一页工作项数量或最近流水线状态。deployments 调用已有 kubectl 上下文，汇总可用副本数与期望值不一致的部署。插件不创建证书或发起发布。

```powershell
python plugins/huawei-cloud/cloud.py issues
python plugins/huawei-cloud/cloud.py pipeline
python plugins/huawei-cloud/cloud.py deployments
```
