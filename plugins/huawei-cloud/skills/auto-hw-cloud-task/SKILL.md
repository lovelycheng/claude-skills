---
name: auto-hw-cloud-task
description: "核对 CodeArts 工作项并拆分任务和工时"
---

# 核对 CodeArts 工作项并拆分任务和工时

从本 SKILL.md 所在目录运行下述命令。需要 Windows 和 Python 3.10+。

先运行 python ../../cloud.py status，若失败则按 [初始化说明](../huawei-init/SKILL.md) 完成配置并复查。不得读取或展示凭据。

运行 python ../../cloud.py issues 仅获取数量，不输出工作项正文。依据用户授权的脱敏需求和已有子任务，按交付物拆分。每项写明依赖、验收条件和工时，合计不得超过给定预算。先展示增量清单，标记可能重复项。用户批准后在授权控制台录入，记录成功项，失败时避免重复创建。
