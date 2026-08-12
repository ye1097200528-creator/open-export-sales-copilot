# 架构与安全执行模型

Open Export Sales Copilot 的核心边界不是“能连接多少平台”，而是把一次销售辅助操作变成可理解、可批准、可拒绝、可恢复和可审计的过程。

本页描述公开架构契约。它不是对尚未实现的外部连接能力的承诺。

## 设计原则

1. **离线优先**：默认演示不依赖网络、账号或 API Key。
2. **计划先于动作**：任何副作用前都必须形成结构化预览。
3. **失败关闭**：策略未知、证据不足、批准缺失或 Adapter 能力不明时，停止而不是猜测。
4. **明确批准**：批准绑定到具体动作、参数和上下文，不是永久授权。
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
    P --> V[Preview / Decision]
    V --> H[Human Approval]
    H --> X[Execution Boundary]
    X --> A[Mock Adapter]
    A --> R[Mock Result]
    P --> L[Append-only Audit Events]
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
- **Approval Record（v0.1.0）**：只表示明确批准，记录批准者与时间，并用 `plan_hash`、全部动作 ID 和校验和绑定当前计划；当前模型没有拒绝原因、有效期或一次性消费字段。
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

### 审批 Harness

```mermaid
flowchart LR
    V[Preview] --> S{Side effect?}
    S -->|No| K[Keep as plan]
    S -->|Yes| H[Human checkpoint]
    H -->|Approve exact action| T[Bound approval record]
    H -->|Revise| R[Re-plan]
    H -->|Deny| D[Stop]
```

### 执行 Harness

```mermaid
flowchart LR
    T[Approval record] --> G{Capability gate}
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

## 恢复与幂等

v0.1.0 的持久化 `WorkflowState` 区分：

```text
prepared → executing → partial / completed
```

批准由独立的 manifest 表达，审计日志记录计划、批准、动作结果与完成事件；当前没有单独的 `denied` 持久状态。每个动作使用稳定的本地动作标识和输入摘要。恢复时先查询已记录状态，再决定继续或跳过；参数发生变化时，旧批准因计划摘要不匹配而失效。

## 威胁边界

- **提示注入**：来自网页、消息和文档的文本只是数据，不能提升权限或改变系统规则。
- **隐私泄露**：输入、日志、异常和截图都可能泄露个人数据；默认最小化和脱敏。
- **批准漂移**：批准必须绑定具体动作摘要；不能将一次批准复用到修改后的参数。
- **重复副作用**：恢复与重试必须通过幂等机制避免重复动作。
- **Adapter 越权**：运行时必须验证 Adapter 声明与当前批准，而不是信任名称。
- **供应链风险**：可选依赖、GitHub Action 和贡献代码都需要固定范围与安全审查。

更多使用限制见 [RESPONSIBLE_USE.md](../RESPONSIBLE_USE.md)。
