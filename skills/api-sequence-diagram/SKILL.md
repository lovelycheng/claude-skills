---
name: api-sequence-diagram
description: "把接口调用链画成时序图"
---

# 把接口调用链画成时序图

定位入口、鉴权、服务层、存储与异步消费者。按实际调用顺序生成 Mermaid sequenceDiagram，使用 alt 表达异常，标出事务提交和消息发送次序。区分代码证据与推断并为关键箭头列文件位置。
