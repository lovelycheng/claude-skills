---
name: publish-pipeline
description: "检查 CodeArts 流水线状态并准备发布审批"
---

# 检查 CodeArts 流水线状态并准备发布审批

从本 SKILL.md 所在目录运行下述命令。需要 Windows 和 Python 3.10+。

先运行 python ../../cloud.py status，若失败则按 [初始化说明](../huawei-init/SKILL.md) 完成配置并复查。不得读取或展示凭据。

运行 python ../../cloud.py pipeline 获取最近一次执行状态。没有流水线 ID 时请用户在本地补充配置。先核对目标环境、分支、提交、测试及回滚版本。列出受影响的阶段，避免把上次运行当成本次。发布需用户明确批准后在授权控制台执行。根据运行编号核验结果，超时先查询，禁止盲目重跑。
