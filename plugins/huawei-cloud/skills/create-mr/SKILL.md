---
name: create-mr
description: "为华为云 CodeArts Repo 准备合并请求"
---

# 为华为云 CodeArts Repo 准备合并请求

从本 SKILL.md 所在目录运行下述命令。需要 Windows 和 Python 3.10+。

先运行 python ../../cloud.py status，若失败则按 [初始化说明](../huawei-init/SKILL.md) 完成配置并复查。不得读取或展示凭据。

用 git diff --stat 和 git log 核对用户指定的目标分支与源分支。确认工作区未提交内容的范围，核对最近评审的提交与当前提交是否相同。先按源和目标查重，再整理变更动机、风险、验证和回滚办法。由用户在已登录的控制台提交或更新。禁止回显含认证信息的 remote URL。
