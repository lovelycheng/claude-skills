---
name: cce-image-version
description: "核对 CCE 部署声明的镜像与运行中的摘要"
---

# 核对 CCE 部署声明的镜像与运行中的摘要

从本 SKILL.md 所在目录运行下述命令。需要 Windows 和 Python 3.10+。

先运行 python ../../cloud.py status，若失败则按 [初始化说明](../huawei-init/SKILL.md) 完成配置并复查。不得读取或展示凭据。

用户确认目标后使用明确的 kubectl --context CONTEXT -n NAMESPACE，分别对 get deployment NAME 和 get pods -l LABEL 使用 jsonpath，仅提取容器名、image 和 imageID。逐容器核对摘要，标记滚动更新中旧副本和缺失的状态，避免根据相同 tag 断言版本一致。

经用户授权后，运行 python ../../cloud.py images 对本机 default 目标做只读汇总。使用已配置的 kubectl，结果不含资源名。汇总异常时在本地进一步核实。
