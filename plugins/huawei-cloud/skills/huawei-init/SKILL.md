---
name: huawei-init
description: "初始化或检查 Windows 本机的华为云 IAM 和 CodeArts 配置"
---

# 初始化或检查 Windows 本机的华为云 IAM 和 CodeArts 配置

从本 SKILL.md 所在目录运行下述命令。需要 Windows 和 Python 3.10+。

运行 python ../../cloud.py init 打开本地表单，由用户在窗口输入信息。禁止通过聊天、命令参数或截图收集登录信息。取消时停止。保存后运行 python ../../cloud.py status，仅确认本机配置。需要编辑元数据时运行 python ../../cloud.py folder，仅打开本地目录。已有配置不会被覆盖。
