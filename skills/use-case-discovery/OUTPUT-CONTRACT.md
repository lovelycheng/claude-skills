# Use Case Discovery 输出契约与评审核验

此文件随 `SKILL.md` 使用。它规定输出的 **最低证据结构**，并非数据库 schema 迁移或要求所有项目重构。

## 1. 记录结构

维护三类**不同成熟度**的产物，允许不同 session 分步写入，原型盘点阶段**不强制生成 Feature 深度分析**：

1. `<output>/<domain>/inventory.json`：范围内已发现动作/来源/分类（`inventory`）及映射记录（`map`）的稳定账本。可按原型 `sourceId` 维护子文件并由 inventory 汇总；不要把同一按钮在两次扫描中重复计算。
2. `<output>/<domain>/<feature-id>.json`：只有 `analyze` 真正追链后才创建/升级的 Feature / Use Case / Policy 证据。
3. `<output>/<domain>/HANDOFF.md`：**每一轮**更新同一个可接续的断点，包括 `mode`、`scopeId`、`processedActionIds`、`nextCursor`、`nextExpectedStep`、`blockedEdges`、模型已读路径/版本和未运行项。用户在下次手动启动 `resume` 时加载它；不能靠聊天记忆代替断点。

`<output>` 是用户指定的可写目录。未获写入授权时按同样结构在回复中交付，注明未落盘。写入前读取旧记录，按稳定 ID 合并。以下均为虚构示例，`unknown` 表示需要现场采集的值。

每个原型 `action_inventory` 条目最少包含 `prototypeId`、`screenId`、`actionId`、`labelZh`、`selectorOrLocation`、`elementType`、`pageState`、`actionClass`、`interactionEvidence`、`prototypeSourcePath`、`prototypeFileSha256`、`frontendMatches`（可为空）、`mappingStatus`、`unresolved`。示例：

```json
{
  "prototypeId": "rooms",
  "screenId": "booking",
  "actionId": "booking.select-time",
  "labelZh": "选择时段",
  "selectorOrLocation": "#booking .time",
  "elementType": "picker",
  "pageState": "default",
  "actionClass": "business_action_candidate",
  "interactionEvidence": "visual_affordance_only",
  "prototypeSourcePath": "prototypes/rooms.html",
  "prototypeFileSha256": "unknown",
  "frontendMatches": [],
  "mappingStatus": "unmapped",
  "unresolved": [
    "缺少事件绑定与现行页面证据"
  ]
}
```

不得把示例的视觉选择器当作已核验事件绑定。对于每个扫描的页面还要给出 `candidateElements`、`classifiedElements`、`unscannedStates`、`nonBusinessActions`，支持检验“全部可点位置”是否被覆盖。分类包含 `business_action_candidate` / `navigation` / `pure_ui` / `decorative_non_action`，交互证据含 `wired_event` / `navigation_only` / `visual_affordance_only` / `disabled_or_conditional` / `runtime_unverified`。

每条实际代码入口 `entry_inventory` 最少有：

```json
{
  "entryId": "rooms:api:reserve",
  "triggerKind": "public_api",
  "actor": "预约人",
  "observedAction": "提交会议室预约",
  "locator": {
    "repo": "booking-api",
    "file": "src/BookingController.java",
    "symbol": "reserve",
    "line": 18
  },
  "sourceClass": "current_code",
  "evidenceStatus": "candidate",
  "reachesFeatureIds": [
    "room.booking"
  ],
  "unresolved": [
    "客户端提交事件待核实"
  ],
  "provenance": {
    "checkout": "unknown",
    "inspectedAt": "unknown"
  }
}
```

Feature 记录示意（数组与键可按实现扩展，但不得去掉关键关系）：

```json
{
  "featureId": "room.booking",
  "domain": "room",
  "nameZh": "会议室预约",
  "aliases": [
    "预订会议室"
  ],
  "goal": "占用选定时段",
  "actor": "预约人",
  "analysisStatus": "discovered",
  "useCases": [
    {
      "id": "room.booking.submit",
      "nameZh": "提交预约",
      "entryIds": [
        "rooms:api:reserve"
      ],
      "preconditions": [
        "时段有效"
      ],
      "results": [
        "生成预约记录或返回冲突"
      ],
      "policyIds": [
        "room.booking.duration"
      ],
      "sourceRefs": [
        "s1"
      ]
    }
  ],
  "policies": [
    {
      "id": "room.booking.duration",
      "nameZh": "单次预约时长上限",
      "configOwner": "unknown",
      "enforcementOwner": "BookingService#reserve",
      "sourceRefs": [
        "s1"
      ],
      "status": "candidate"
    }
  ],
  "sourceRefs": [
    {
      "id": "s1",
      "repo": "booking-api",
      "file": "src/BookingService.java",
      "symbol": "reserve",
      "startLine": 21,
      "endLine": 45,
      "sourceClass": "current_code",
      "sha256": "unknown",
      "inspectedAt": "unknown"
    }
  ],
  "unresolvedEdges": [
    "页面到 API 的调用尚未联通",
    "时长上限的配置来源待查"
  ],
  "negativeMatches": [
    "取消与提交预约的目标不同"
  ],
  "indexTargets": [
    {
      "phraseZh": "提交预约",
      "targetSourceRef": "s1",
      "association": "primary",
      "evidenceStatus": "candidate"
    }
  ]
}
```

示例中的候选记录不可作为验证结果。只有截图时用图片编号和区域代替 DOM 选择器。

## 2. 分阶段执行状态与断点

`inventory` 阶段可完整而 `analyze` 尚未开始。区分下面两个进度：

- **原型盘点覆盖**：选定原型的页面/状态数；每屏可操作/疑似可操作元素计数；已经枚举、过滤为非业务和无法检查的数量。对动态生成、远程 iframe、canvas、手势、权限态等未覆盖状态记录 `coverageBlindspots`。
- **实现映射/业务分析覆盖**：`mappingStatus` = `unmapped | matched_candidate | ui_mapped | backend_mapped | ambiguous | not_found | not_in_workspace`；Feature 的 `analysisStatus` = `discovered | ui_mapped | backend_mapped | behavior_reviewed | reviewed`。不能因原型中能点击就跳到 `backend_mapped`。

`HANDOFF.md` 必须能在**新 session 不依赖上一轮对话**的前提下回答：`scopeId` 是什么？这个模式已经处理了哪些 `actionId`？下一批游标是什么？还有哪些原型页面状态没检查？当前 Feature 的链路断在哪个类/调用？下一轮只允许做什么？如文件发生变化如何复核 SHA？最近一次究竟有没有运行构建、浏览器或 KB 查询？

**推荐停止预算**：一次 inventory 盘点一份原型及可达页面（过大时按页面记录 partial）；一次 map 最多 10 个动作；一次 analyze 一个 Feature（涉及 1–2 个紧密相关用例可连续分析）；一次 review 核对该批已分析 Feature。用户下一次**明确手动**触发后才继续。

恢复前核对版本。变更影响已记录的调用边时，标记相关记录为 `stale_or_conflict`，先复核再续查。游标指向下一个未处理项，结束时为 `null`。不能跨阶段自动执行。

## 3. 证据类别与状态

`sourceClass`：
- `current_code`：已回读当前检出源文件；
- `prototype`：UI 原型/截图/设计版本；
- `historical_doc`：旧 PRD、ADR、上下文文档或旧自动分析；
- `runtime_config`：实际任务启停或配置数据（只有实际获准读取时才可标）；
- `test`：已回读相关 fixture/调用/断言的测试文件。

`evidenceStatus`：
- `candidate`：仅字面/页面名/旧文档命中；
- `prototype_only`：只有原型行为，未找到当前前端实现；
- `ui_unlinked`：找到 UI 操作，API/业务链仍不完整；
- `handler_found_schedule_unverified`：找到 Job handler，未核当前任务是否启用；
- `verified_static`：当前源码的入口和影响已经读到，静态链可追；
- `behavior_reviewed`：关键成功/失败条件、状态/数据更新、外部副作用与异常出口都已核对；
- `runtime_verified`：对应环境/版本有真实可用运行证据（不能从源码自动晋级）；
- `stale_or_conflict`：来源与当前实现矛盾，必须列具体差异；
- `unresolved`：入口或调用链缺失，记录所查范围和缺口。

另记 `scopeComplete` / `coverageScope`，不应使用单个“已完成”掩盖同一 Feature 中不同入口的状态。文档“较新”不天然比当前代码更接近运行现状。

## 4. 功能归并准则

对两个触发动作，要比较：**参与者、业务目标、业务对象身份、状态迁移/副作用、规则前提**。同一 Feature 下不同用例可以共享 Policy；同一 Service 类多个方法可能属于不同 Feature。

- **命名优先用户动作**：例如“用户取消订单申请”优于“CancelService”。
- **主代码入口 vs 协作者**：按钮/提交 Controller + 用例编排 = primary；规则判定 = policy；Mapper、通用发送告警、DTO = dependency。只允许 `primary` 高权重绑定主业务短语；不能将关联词全复制到协作者。
- **共享的后台规则**：Admin 写入的 config 存储、Order 的规则查询和最终提交守卫分别建边，不凭配置页面名称判断执行方。
- **差异化用户端**：APP/小程序/H5 的渠道/版本/开关不同则明确拆出适用条件；未证实时不合并。
- **离线 Job**：找业务对象、调度频率配置证据、更新目标和后续链，单独建定时 Use Case；只因 Job 名含“退款”不归入 C 端发起退款用例。

## 5. HTML 页面与检索词

HTML 面向人：页首展示中文 Feature、范围/确认状态、入口来源覆盖；下方有横向主线（动作/状态）、Use Case、Policy 及“配置方—判断方—业务执行方”三列；代码证据路径可复制、定位到仓和符号；显示原型/现行前端不一致、未解析调用边和源版本。HTML 必须逃逸由源数据读取的文本；默认无远程 JS/CDN/自动网络请求、不包含令牌、用户数据或真实环境地址。

建议独立维护结构化源，HTML 为派生视图；禁止直接把 `docs-site/docs/` 或 `site/` 当维护源。若当前实现阶段没有生成脚本，可以先提交结构化账本与静态 HTML 草案，但不得宣称自动同步已工作。

可选的中文定位清单只含 `中文用词 / 同义词 / repo / path / symbol / 角色(primary|policy|support) / 证据状态`；不得给无关通用依赖加主功能词。**本技能没有权限直接改运行 KB，真实索引更新须作为独立获准任务完成。**

## 6. 验收问题与质量闸门

至少对每批核查：
1. **入口覆盖**：报告中是否有本次枚举的页面动作总数、后台动作总数、Job handler 数、MQ/回调数及未连通数？“未扫描”的仓是否列明？
2. **真实主线**：提交预约的候选记录能否回到提交入口和执行方法？是否误指了后台配置页面？
3. **Policy 职责**：后台修改配置与预约提交校验是否被分别索引？
4. **不误绑**：通用告警客户端 不应成为“券核销”“领取”的主实现。
5. **历史原型**：只有旧 HTML 按钮、无当前前端路径时，不得标实现完成。
6. **任务调度**：找到 `@XxlJob` 但无法访问当前调度中心时，不得标“正在运行”。
7. **冲突裁定**：旧业务文档规定与当前源码矛盾时，同时记录“历史意图/代码现状/未核验部署”，不要抹掉其中一方。
8. **索引价值**：以真实中文短语对比原 KB 结果，关注 Top-3/Top-5 的正确入口召回、无关主入口误命中；未跑 KB 查询不得编写改善百分比。

## 7. 报告摘要模板

```text
STATE: partial | complete | blocked
TASK_ID: use_case_discovery_<scope>
SCOPE: 本次实际扫描的仓库/目录/检出
MODE: inventory | map | analyze | review | resume
SOURCE_ID: 当前原型/范围 ID
ENTRY_COUNTS: frontend=... admin=... job=... external=... prototype=...
COVERAGE: inspectedScreens=.../totalScreens=... classifiedActions=.../candidateActions=... blindspots=...
SESSION_CURSOR: lastProcessed=... nextCursor=... handoff=...
FEATURE_COUNTS: candidate=... verified_static=... behavior_reviewed=...
UNRESOLVED: 未核实页面/未知任务调度/跨仓断链
CHANGED: 仅发现文档/结构化清单/HTML；或列明未写文件
TESTS: 未运行或列实际记录
NEXT_EXPECTED_STEP: 下一批入口/复核动作/真实KB检索验收
```

完成批次前回读主路径的关键源码。当前批次结束不代表全仓分析完成。
