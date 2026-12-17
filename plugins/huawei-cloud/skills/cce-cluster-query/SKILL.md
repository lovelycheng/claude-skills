---
name: cce-cluster-query
description: "检查 CCE 集群中工作负载的健康状态"
---

# 检查 CCE 集群中工作负载的健康状态

从本 SKILL.md 所在目录运行下述命令。需要 Windows 和 Python 3.10+。

先运行 python ../../cloud.py status，若失败则按 [初始化说明](../huawei-init/SKILL.md) 完成配置并复查。不得读取或展示凭据。

通过 python ../../cloud.py folder 让用户在本机核对 cce/targets.tsv 的目标与当前 kubeconfig。仅在已获授权时使用明确的 context 和 namespace 运行 kubectl --context CONTEXT -n NAMESPACE get deployments。按期望、副本可用数和更新数排查，详情只给事件原因和时间。不要切换默认上下文、申请证书或导出 Secret。

经用户授权后，运行 python ../../cloud.py deployments 对本机 default 目标做只读汇总。使用已配置的 kubectl，结果不含资源名。汇总异常时在本地进一步核实。
