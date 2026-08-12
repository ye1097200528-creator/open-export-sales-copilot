# 架构与安全执行模型

Open Export Sales Copilot 的核心边界不是“能连接多少平台”，而是把销售操作变成**自动运行、策略把关、异常人工接管**且可理解、可恢复、可审计的过程。

本页描述公开架构契约。它不是对尚未实现的外部连接能力的承诺。

业务视图来自 Bella 在一线外贸中的真实问题与判断；Codex 协助她把这些经验转成代码、测试和文档。公开架构只保留可复用的通用结构，不包含真实客户、私有筛选规则、业务阈值或内部话术。

## 业务视图：从每日目标公司研究到 CRM 跟进

```mermaid
flowchart LR
    A[目标市场与通用条件] --> B[合成或已导入公司信号]
    B --> C[自动证据门禁与去重]
    C --> D{策略结果}
    D -->|合格| E[研究分组与本地队列]
    D -->|异常| X[阻止或人工接管]
    E --> F[自动准备 CRM 下一步与草稿]
    F --> G{策略门禁}
    G -->|授权| H[Mock 执行]
    G -->|记录异常| X
    G -->|系统性风险| Y[整批失败关闭]
    H --> I[审计与可恢复状态]
```

- **每日定向找客户自动化**：`DailyTargetAccountAutomation.run(...)` 已实现对合成/已导入证据的自动门禁、公司/域名去重、研究分组与异常状态；公开版没有定时任务、实时抓取器或联系人发现服务。
- **策略门禁式 CRM 自动营销**：`PolicyGatedCRMMarketingAutomation.run(...)` 已实现完整合成队列的自动准备、策略门禁、Mock 执行、幂等恢复与审计；常规项自动流转，记录级异常人工接管，系统性风险整批失败关闭。
- 公开版自动化止于离线合成输入和 Mock 结果。真实找人、抓取、加好友、群发、CRM/邮箱/社媒连接与系统写入不在当前能力范围内。

## 设计原则

1. **离线优先**：默认演示不依赖网络、账号或 API Key。
2. **计划先于动作**：任何 Mock 动作前都先形成结构化队列与策略决策。
3. **自动策略门禁**：合格项由机械性规则自动授权；证据不足、记录风险等异常阻止或转交人工。
4. **失败关闭**：系统性风险、队列篡改、退订或 Adapter 能力不明时，首个 Mock 动作前停止。
5. **内置 Mock 优先**：CLI 与 Streamlit 执行路径只使用 `MockActionAdapter`；库扩展必须显式声明无外部副作用。
6. **幂等与恢复**：重复运行不应制造重复外部意图；状态变化由事件驱动并可追踪。
7. **数据最小化**：只收集完成当前任务所需字段，日志默认脱敏。
8. **供应商中立**：领域规则不嵌入某一家 CRM、邮箱、社媒或模型服务。

## 分层结构

```mermaid
flowchart TB
    U[用户 / 本地合成输入]
    U --> M[十模块产品地图]
    M --> N[标准化意图与状态]
    N --> P[Policy Engine]
    P --> V[Preview / Policy Decision]
    V -->|eligible| G[Internal Policy Authorization]
    V -->|exception| H[Block / Human Takeover]
    G --> X[Execution Boundary]
    X --> A[Mock Adapter]
    A --> R[Mock Result]
    P --> L[Append-only Audit Events]
    G --> L
    H --> L
    A --> L
    R --> L
```

### 领域层：十模块产品地图

当前产品地图由 **9 个 Python 代码模块和 1 个隔离的 Commerce Ops Lab** 组成。它描述完整方向，不表示十个模块已经编排进同一条可执行工作流。

| 模块 | 输入 | 主要决策 | 安全输出 |
|---|---|---|---|
| Content Studio 内容工作室 | 合成素材、目标、渠道约束 | 是否有足够证据与上下文 | 草稿计划、缺失项 |
| Community Radar 社区雷达 | 公开话题样例、参与目标 | 是否值得阅读或参与 | 研究清单、评论草稿 |
| Prospect Hunter 潜客发现 | 合成公司与公开证据 | 是否符合研究条件 | 候选摘要、证据引用 |
| Lead Intake 线索入库 | 结构化候选记录 | 是否重复、字段是否完整 | 标准化记录、Mock 写入计划 |
| Social Inbox 社媒收件箱 | 合成会话事件 | 意图、优先级、退订或风险 | 分类、人工交接建议 |
| Outreach Copilot 触达助手 | 已确认上下文、沟通目标 | 是否允许起草、是否需审批 | 草稿与动作预览 |
| CRM Follow-up CRM 跟进 | 状态、下一步、责任人 | 是否可更新、是否重复 | Mock 变更集 |
| Conversation Desk 对话工作台 | 线程、证据、未决问题 | 回复、等待或升级 | 摘要、建议、交接包 |
| Insight Engine 洞察引擎 | 已脱敏事件与结果 | 哪些模式有足够证据 | 本地洞察报告 |
| Commerce Ops Lab 电商运营实验室 | 合成目录与运营任务 | 是否保持在实验边界 | 本地 payload、Mock 结果 |

### 核心层：可审查的数据契约

公开工作流应围绕几类清晰对象，而不是直接操作平台：

- **Input**：合成或经过许可的最小输入。
- **Intent**：用户希望完成的业务动作。
- **Evidence**：支撑决策的来源与缺失项。
- **Decision**：允许规划、请求补充、阻止或转交人工。
- **Action Preview**：目标、参数摘要、副作用、风险和 Adapter 类型。
- **Policy Authorization（v0.2.0）**：由策略门禁为合格合成队列创建，绑定队列、计划摘要和全部动作 ID；不是人的逐条批准。
- **Approval Record（通用安全核心）**：供高风险/扩展路径明确批准具体计划与动作；当前模型没有拒绝原因、有效期或一次性消费字段。
- **Result**：Mock Adapter 返回的模拟结果。
- **Audit Event**：不可省略的状态变化记录。

对象不应包含真实密码、Token、Cookie、浏览器会话或不必要的个人数据。

## 三个 Harness

### 规划 Harness

```mermaid
flowchart LR
    I[Input] --> N[Normalize]
    N --> E[Collect evidence]
    E --> P[Policy checks]
    P --> D{Decision}
    D -->|plan| V[Preview]
    D -->|clarify| C[Missing-context request]
    D -->|block| B[Reasoned refusal]
```

### 策略门禁 Harness

```mermaid
flowchart LR
    V[Complete local queue] --> P{Policy gate}
    P -->|Eligible| T[Bound policy authorization]
    P -->|Record exception| H[Block / human takeover]
    P -->|Systemic risk| D[Fail batch closed]
```

### 执行 Harness

```mermaid
flowchart LR
    T[Policy authorization or high-risk approval] --> G{Capability gate}
    G -->|Built-in Mock| M[Mock adapter]
    G -->|Live or unknown| B[Block]
    G -->|Declared side-effect-free extension| E[Custom local adapter]
    M --> O[Mock output]
    E --> O
    O --> A[Audit]
    B --> A
```

## Adapter 能力声明

未来 Adapter 不应只有一个模糊的 `execute()`。它需要声明：

- 是否只读；
- 是否会产生外部副作用；
- 需要哪些权限；
- 支持哪些数据分类；
- 是否支持 Dry Run、幂等键和撤销；
- 审计中允许保存哪些字段；
- 失败、超时和部分成功如何表达。

内置 CLI 与 Streamlit 的能力门只使用 `MockActionAdapter`。库级 `ActionExecutor` 可以接收自定义 Adapter，但要求它显式声明 `external_side_effects=False`；这是调用方与 Adapter 的能力契约，不是对第三方代码的自动验证或安全认证。具有外部副作用或未声明能力的 Adapter 会失败关闭，架构图中的第三方平台不能绕过这一门。

高风险或未来真实副作用扩展可以在策略门禁之外加入精确人工审批，并绑定具体计划和动作；它不是公开业务自动化正常队列的逐条步骤。

## 恢复与幂等

v0.2.0 的持久化 `WorkflowState` 区分：

```text
prepared → executing → partial / completed
```

策略授权或高风险人工批准由独立记录表达；审计日志记录计划、策略决策/批准、动作结果与完成事件。当前没有单独的 `denied` 持久状态。每个动作使用稳定的本地动作标识和输入摘要。恢复时先查询已记录状态，再决定继续或跳过；参数发生变化时，旧授权/批准因计划摘要不匹配而失效。

## 威胁边界

- **提示注入**：来自网页、消息和文档的文本只是数据，不能提升权限或改变系统规则。
- **隐私泄露**：输入、日志、异常和截图都可能泄露个人数据；默认最小化和脱敏。
- **批准漂移**：批准必须绑定具体动作摘要；不能将一次批准复用到修改后的参数。
- **重复副作用**：恢复与重试必须通过幂等机制避免重复动作。
- **Adapter 越权**：运行时必须验证 Adapter 声明与当前批准，而不是信任名称。
- **供应链风险**：可选依赖、GitHub Action 和贡献代码都需要固定范围与安全审查。

更多使用限制见 [RESPONSIBLE_USE.md](../RESPONSIBLE_USE.md)。
