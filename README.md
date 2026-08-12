<p align="center">
  <strong>简体中文</strong> · <a href="README.en.md">English</a>
</p>

# Open Export Sales Copilot

[![CI](https://github.com/ye1097200528-creator/open-export-sales-copilot/actions/workflows/ci.yml/badge.svg)](https://github.com/ye1097200528-creator/open-export-sales-copilot/actions/workflows/ci.yml)
![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3776AB)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-0f766e.svg)](LICENSE)

> 面向外贸业务员、独立开发者和销售运营人员：把“今天值得研究哪些目标公司”和“CRM 里的线索下一步怎么跟进”，变成**自动运行、策略把关、异常人工接管、可恢复、可审计**的本地工作流。

公开版提供一个无需账号、无需 API Key、不会发送消息或写入外部系统的合成数据演示。它不是自动 SDR，也不是另一个 CRM；它展示的是如何让常规安全项自动流转，让例外和系统性风险停在可解释的人工接管点。

## 两条核心业务链路

| 业务链路 | 每天解决什么 | 公开版输出 | 当前状态 |
|---|---|---|---|
| **每日定向找客户自动化** | 根据使用者给出的目标市场与通用条件，自动整理合成或已导入的公司信号，执行证据门禁、去重和研究分组 | 来源摘要、缺失项、候选公司、重复检查与待接管项 | **离线合成自动化可运行**；无 scheduler、实时发现 Connector 或自动平台互动 |
| **策略门禁式 CRM 自动营销** | 把已授权线索自动整理为资格判断、CRM 下一步、触达草稿和风险决策 | 本地队列、策略授权、Mock CRM/邮件/社媒结果、审计与恢复状态 | **完整本地合成链路可自动运行**：prepare → policy gate → Mock execute → audit/resume；无真实外部连接 |

私人工作流按每日节奏自动运行；公开净室版保留可自动执行的离线流程形状，但不包含 scheduler 或后台定时任务。这里的“自动营销”表示合成队列默认自动经过策略门禁并进入 Mock 执行；它不代表无人值守抓取、加好友、群发或真实 CRM 写入。

这两条链路不只存在于架构图中：[`DailyTargetAccountAutomation`](src/export_sales_copilot/workflows/daily_target_account_research.py) 可自动执行离线证据门禁、公司/域名去重和研究分组；[`PolicyGatedCRMMarketingAutomation`](src/export_sales_copilot/workflows/policy_gated_crm_marketing.py) 一次调用即可运行“整批准备 → 自动策略门禁 → Mock 执行 → 审计/恢复”。常规合格项不需要逐条人工批准；缺少证据、调用方声明的策略风险等异常进入 `manual_handoff`，重复、退订或缺少同意会被阻止，系统性风险则在首个 Mock 动作前整批失败关闭。其行为由 [公开工作流测试](tests/test_public_workflows.py) 直接验证。

```mermaid
flowchart LR
    A[目标市场与通用条件] --> B[合成或已导入的公司信号]
    B --> C[自动证据门禁与去重]
    C --> D{策略结果}
    D -->|合格| E[研究分组与本地队列]
    D -->|异常| X[阻止或人工接管]
    E --> F[自动准备 CRM 下一步与草稿]
    F --> G{策略门禁}
    G -->|授权| H[Mock CRM / 邮件 / 社媒结果]
    G -->|记录异常| X
    G -->|系统性风险| Y[整批失败关闭]
    H --> I[审计与可恢复状态]
```

公开仓库不包含实际客户名单、私有筛选规则、关键词、权重、阈值、频率、渠道配额或内部话术；示例只使用合成输入和通用字段。

### 从真实项目到公开净室版

这个仓库不是把私人项目删掉几个字段后直接公开，而是从业务问题重新建模、重新实现和重新测试的**净室版本**。它只保留可复用的流程形状与安全不变量：

| 一线工作流中的通用问题 | 公开净室版如何表达 |
|---|---|
| 每日找客户中的自动研究、证据整理、去重、建档前校验与首触达队列 | 合成公司信号的自动证据门禁、标准化/去重、研究分组和待接管状态 |
| 首次触达后的退信候补、断点恢复与 CRM 交接 | 合成结果、退订/风险阻止分支、幂等与部分失败恢复测试、Mock CRM 结果与审计 |
| CRM 自动营销中的到期队列、草稿与策略把关 | 合成队列自动准备、逐项策略决策、队列完整性校验与内部策略授权 |
| 队列串行处理、退信分类、锁与恢复、CRM 回写 | 顺序 Mock 执行、合成消息分类、状态与恢复原语、通用 Mock payload；异常人工接管，不做真实回写 |

公开版只使用合成数据、离线自动化、策略门禁、异常人工接管、Mock Adapter 和可复现测试；不复制私人仓库代码，也不公开真实数量、配额、时间间隔、市场规则、平台 ID、公司品牌或内部话术。精确人工审批仍可作为高风险扩展控制，但不是两条正常业务链路的逐条必经步骤。

### 为什么我做这个项目

我叫 Bella，大学学的是软件工程，但我不喜欢传统的手写代码，也没有把开发作为职业。毕业后我选择了一线外贸，此后从未从事专业软件开发工作。

2026 年开始使用 Codex 后，我重新把技术基础与一线外贸经验连接起来。Codex 降低了重新学习和动手创造的门槛：不必先掌握完整技术栈，我可以从每天遇到的真实业务问题出发，边做边学，把想法变成能运行、能测试、能持续改进的自动化工作流。找客户、CRM 跟进、草稿、退信和异常处理中的业务判断来自我的一线经验；Codex 协助我把这些判断转成代码、测试和文档。现在，当我想到一种更好的工作方式，我可以亲手做出原型，再用测试与安全边界检查它。

![Open Export Sales Copilot：输入、策略决策、异常人工接管、本地模拟结果与审计](docs/assets/hero.svg)

![合成数据 Streamlit 产品界面：安全工作区、平台全景与策略门禁核心](docs/assets/demo.png)

<table>
  <tr>
    <td width="50%" valign="top">
      <strong>默认：只规划</strong><br><br>
      <code>export-sales-copilot demo</code><br><br>
      读取虚构输入，生成决策、风险提示和待审批预览，不执行任何动作。
    </td>
    <td width="50%" valign="top">
      <strong>明确批准：也只运行 Mock</strong><br><br>
      <code>export-sales-copilot demo --approve</code><br><br>
      将批准交给本地 Mock Adapter，产生模拟结果与审计记录；绝不外发。
    </td>
  </tr>
</table>

上面的 `demo` / `demo --approve` 是通用安全核心的 CLI 教学演示，不是两条业务自动化的命令行入口。两条业务链路当前通过 Python library API 与测试运行；仓库没有为它们虚构尚未实现的 CLI 子命令。

![公开版可运行、真实工作架构说明与未来适配器的平台状态图](docs/assets/platform-map.svg)

## 你会看到什么

两条业务自动化的正常路径是：

```text
合成输入 → 自动决策与策略门禁 → 本地 Mock 结果 → 审计与恢复
```

异常路径会阻止当前记录、转交人工，或在系统性风险下整批失败关闭。精确人工审批是通用安全核心提供的高风险/扩展 Harness，不是正常队列的逐条步骤。

它希望带来的不是“更多自动发送”，而是这些业务结果：

- **发送前看见后果**：先显示接收方、内容摘要、风险与目标 Adapter。
- **让常规项自动流转**：机械性、可解释的规则自动处理合格项，异常才进入人工接管。
- **失败后能继续**：状态与事件可保存，重复运行不应制造重复动作。
- **说得清发生了什么**：策略决策、时间、动作摘要与结果进入审计轨迹；高风险扩展若采用人工审批，可另行绑定计划摘要与全部动作 ID。
- **换平台不换安全原则**：平台连接被隔离为 Adapter；策略与流程不依赖某一家供应商。
- **用合成数据学习**：首次体验不需要真实客户、账号、Cookie、Token 或公司资料。

## 无需代码基础的一键体验

### 图形界面

先下载或克隆项目，然后：

- **macOS**：双击 `launch_demo.command`，或在终端运行 `./launch_demo.command`。
- **Windows**：双击 `launch_demo.bat`。

启动器只打开本地 Streamlit 演示。界面**默认使用简体中文**，可在侧边栏随时切换 `中文 / English`；切换语言不会重置已经运行的流程或审计状态。按钮、草稿、风险检查、模拟结果和审计轨迹都会完整切换语言。

演示使用虚构数据和 Mock Adapter，不需要 API Key；首次运行通常需要联网下载 Streamlit 等演示依赖，应用本身不会连接业务平台。

### 命令行

安装后运行：

```bash
export-sales-copilot demo
```

如果想在一次新的合成演示运行中观察批准路径：

```bash
export-sales-copilot demo --approve
```

`--approve` 会为本次生成的计划创建一条绑定 `plan_hash` 与全部动作 ID 的批准记录；它**不代表真实发送**，也不会复用上一次命令的计划。内置 CLI 只产生本地 Mock 结果。

## 开发者从源码运行

需要 Python 3.9 或更高版本。

```bash
git clone https://github.com/ye1097200528-creator/open-export-sales-copilot.git
cd open-export-sales-copilot
python -m pip install -e .
export-sales-copilot demo
```

不安装项目也可以直接运行 CLI：

```bash
PYTHONPATH=src python -m export_sales_copilot.cli demo
```

运行可选图形界面：

```bash
python -m pip install -e ".[demo]"
streamlit run app.py
```

开发与测试：

```bash
python -m pip install -e ".[dev]"
pytest
```

### 依赖说明

| 场景 | 必需 | 不需要 |
|---|---|---|
| No-key CLI 演示 | Python 3.9+ | API Key、Node.js、浏览器自动化、外部账号 |
| Streamlit 图形演示 | Python 3.9+、可选依赖 `demo`、现代浏览器 | OpenAI API、CRM、邮箱或社媒登录 |
| 阅读文档与合成样例 | GitHub 或本地文件查看器 | Python、网络服务、第三方账号 |
| 未来外部 Adapter | 尚未在公开版提供 | 不应根据架构图推断已经可用 |

Node.js、Playwright、OpenAI API 与外部平台均不是 no-key 演示依赖。

## 三条关键 Harness

### 1. 规划 Harness：先形成可审阅计划

```mermaid
flowchart LR
    A[合成输入] --> B[标准化]
    B --> C[策略检查]
    C --> D{决策}
    D -->|允许规划| E[动作预览]
    D -->|信息不足| F[请求补充]
    D -->|禁止| G[拒绝并说明]
```

### 2. 策略门禁 Harness：正常项自动、异常项接管

```mermaid
flowchart LR
    A[完整本地队列] --> B{策略门禁}
    B -->|合格| C[内部策略授权]
    B -->|记录异常| D[阻止或人工接管]
    B -->|系统性风险| E[整批失败关闭]
    C --> F[进入 Mock 执行边界]
    D --> G[记录原因]
    E --> G
```

高风险或未来真实副作用扩展仍可在策略门禁之外增加精确人工审批，绑定具体计划与动作；公开业务自动化的正常合成路径不要求逐条批准。

### 3. 执行 Harness：公开自动化只允许 Mock

```mermaid
flowchart LR
    A[策略授权或高风险批准记录] --> B{Adapter 类型}
    B -->|Mock| C[本地模拟执行]
    B -->|任何真实 Adapter| D[公开版拒绝]
    C --> E[模拟结果]
    D --> F[拒绝原因]
    E --> G[追加审计事件]
    F --> G
```

内置 CLI 与 Streamlit 只使用 `MockActionAdapter`。作为库使用时，执行边界也可以接收自定义 Adapter，但它必须显式声明 `external_side_effects=False`；这是扩展契约，不是对任意第三方实现的安全认证，声明不明或具有外部副作用的 Adapter 会被拒绝。

## 十个模块

十个模块是一张产品地图：当前有 **9 个 Python 代码模块 + 1 个隔离的 Commerce Ops Lab**。公开版以合成输入、规则、计划、Mock 输出和文档化参考流程为主；模块名称不等于某个平台已经接入，也不表示十个模块都进入同一条可执行工作流。

| 模块 | 解决的问题 | 公开版表达 |
|---|---|---|
| **Content Studio · 内容工作室** | 把素材整理为可审阅的内容草稿 | 合成素材、草稿计划与检查清单 |
| **Community Radar · 社区雷达** | 发现值得学习或参与的公开讨论 | 离线示例与研究计划，不抓取网站 |
| **Prospect Hunter · 潜客发现** | 组织公开研究线索与判断依据 | 合成公司与证据字段 |
| **Lead Intake · 线索入库** | 标准化、去重并标记缺失信息 | 本地结构化记录与 Mock 入库 |
| **Social Inbox · 社媒收件箱** | 统一整理跨渠道会话意图 | 合成消息分类，不连接真实收件箱 |
| **Outreach Copilot · 触达助手** | 生成可审阅的触达建议 | 只生成草稿；禁止真实发送 |
| **CRM Follow-up · CRM 跟进** | 明确下一步、负责人和跟进状态 | Mock CRM 变更预览 |
| **Conversation Desk · 对话工作台** | 汇总上下文、风险与待确认事项 | 合成线程与人工交接建议 |
| **Insight Engine · 洞察引擎** | 从过程与结果中提取可复用经验 | 本地事件与示例报告 |
| **Commerce Ops Lab · 电商运营实验室** | 安全试验目录、内容和运营流程 | 独立实验区；不写入真实店铺 |

## 四条产品旅程

以下四条描述产品协作；其中第 2、3 条已有可运行的离线 Python workflow，第 1、4 条仍以参考旅程为主。Streamlit 当前提供并测试 **1 条**完整交互旅程。

1. **内容与社区准备**：Content Studio → Community Radar → 人工选择 → 本地草稿包。
2. **每日定向找客户自动化（离线合成 workflow 已实现）**：目标市场与通用条件 → 合成/已导入公司信号 → 自动证据门禁与去重 → 研究分组/异常接管；无定时器或实时发现 Connector。
3. **策略门禁式 CRM 自动营销（本地合成链路已实现）**：整批准备 → 自动策略门禁 → Mock 执行 → 异常人工接管、恢复与审计；无真实外部连接。
4. **复盘与电商实验**：CRM Follow-up / Conversation Desk → Insight Engine → Commerce Ops Lab。

旅程的逐步输入、决策点和输出见 [docs/journeys.md](docs/journeys.md)。

## 平台与工具全景

本项目公开说明的工具与平台包括：ChatGPT Work、Codex、OpenAI API、LinkedIn、Google/公开网页、Meta Business Suite、Facebook Messenger、Instagram、Feishu Bitable CRM、Aliyun Mail SMTP/IMAP、Shopify、GitHub、Chrome、Playwright、Python、Node.js、Streamlit、Markdown/JSON，以及路线图中的 CSV 与 macOS Keychain。

| 业务阶段 | 平台与工具 | 在链路中的角色 | 公开版当前状态 |
|---|---|---|---|
| 目标公司研究 | Google/公开网页、LinkedIn、Chrome、Playwright | 私人每日自动化的真实背景；公开版只接收合成或已导入信号 | 无 scheduler、登录、实时抓取、自动互动或发现 Connector |
| 判断与清洗 | Python、Community Radar、Prospect Hunter、Lead Intake | 自动执行证据门禁、去重、分组并隔离异常 | `DailyTargetAccountAutomation` 可离线运行；不自动发现真实联系人 |
| CRM 工作台 | Feishu Bitable CRM、CRM Follow-up | 承接候选记录、下一步和跟进状态 | `PolicyGatedCRMMarketingAutomation` 可自动运行合成队列；不写入真实 Feishu CRM |
| 草稿与对话 | ChatGPT Work、可选 OpenAI API、Outreach Copilot、Conversation Desk | 研究协作背景，以及触达草稿或回复文本生成 | OpenAI provider 仅为 library API；ChatGPT Work 不作为运行依赖 |
| 渠道交接 | Aliyun Mail、Meta Business Suite、Facebook Messenger、Instagram | 邮件与社媒跟进的目标渠道背景 | 仅架构说明；不读取、不发送、不发布 |
| 策略与审计 | Streamlit、Python、GitHub | 自动策略门禁、异常人工接管、本地 Mock 结果和可复现协作 | 公开版可运行；GitHub 不用于保存秘密或客户数据 |

但“出现在架构图中”不等于“公开版已经连接”：

### A · 公开版可运行

- Python CLI、可选 Streamlit 图形界面
- 可选 OpenAI API provider（当前为 library API）：使用用户自己的 Key 和明确设置的 `OPENAI_MODEL`，通过 Responses API 生成触达草稿或回复文本，不直接外发；仓库不写死模型名称
- Markdown 文档、JSON 合成样例与本地 JSON 输出；CSV 导入导出约定仍在路线图中
- Mock Adapters、规则检查、批准记录与审计轨迹
- GitHub 作为源码、Issue 与协作载体

### B · 真实工作中使用 / 公开版仅架构说明

- ChatGPT Work、Codex
- LinkedIn、Google/公开网页
- Meta Business Suite、Facebook Messenger、Instagram
- Feishu Bitable CRM、Aliyun Mail SMTP/IMAP、Shopify
- Chrome、Playwright、Node.js、macOS Keychain

公开仓库不包含这些平台的账号自动化、登录状态、Cookie、Token、真实 API 调用或网络写入实现。

### C · 未来 Adapter 候选

Feishu Bitable、Aliyun Mail、Shopify、Meta inbox、macOS Keychain 与合规的浏览器研究可以作为未来候选。它们不是当前功能或交付承诺。LinkedIn 保持人工/导入优先；除非未来存在并实现合规的官方集成路径，否则不承诺自动操作。

完整状态、边界与扩展原则见 [docs/platforms.md](docs/platforms.md)。

## 我们和什么不同

| 类别 | 它通常负责 | Open Export Sales Copilot 的边界 |
|---|---|---|
| 自动 SDR / 群发工具 | 自动找人并大量外联 | 不以无人值守发送为目标；公开版绝不外发 |
| CRM | 保存客户、商机和活动 | 不替代 CRM；在执行前提供计划、策略、审批与审计层 |
| n8n 等通用编排器 | 连接任意系统并运行工作流 | 不替代通用编排；提供外贸销售领域的参考旅程、安全规则与评测样例 |
| 通用审批系统 | 为各种 Agent 提供批准基础设施 | 不建设通用审批平台；专注销售中的隐私、退订、重复触达、承诺与证据风险 |
| Prompt / Skill 合集 | 提供可复制的指令 | 不只生成文本；强调状态、决策、批准、Mock 执行和审计的完整链路 |

## 安全边界

公开版坚持以下不变量：

- 两条业务自动化默认由策略门禁授权合格的合成动作；记录级异常被阻止或转交人工，系统性风险在首个 Mock 动作前整批失败关闭。
- 内置 CLI、Streamlit 与两条公开业务 workflow 只调用 Mock Adapter；库扩展只能接收显式声明无外部副作用的 Adapter。
- 通用安全核心仍支持绑定具体计划与动作的人工批准，供高风险/扩展场景使用；它不是正常合成队列的逐条必经步骤。
- 不包含真实客户、联系人、消息、账号、内部 ID、价格、话术或业务阈值。
- 不保存或提交 Token、Cookie、密码、浏览器会话、OAuth 文件或 `.env`。
- 不提供隐蔽抓取、规避平台限制、自动群发或绕过同意机制的能力。
- 退订、拒绝联系、缺少证据、法律/合同/价格承诺等信号应阻止自动动作或转交人工。
- 浏览器研究只能面向有权访问的公开信息，并受网站条款、robots 指令和适用法律约束。
- 日志应最小化个人数据，并允许脱敏、保留期限和删除策略。

使用前请阅读 [RESPONSIBLE_USE.md](RESPONSIBLE_USE.md) 与 [SECURITY.md](SECURITY.md)。

## 可验证的安全证据

当前本地发布检查包含 **70 项自动测试**；`src/export_sales_copilot` Python 包的语句覆盖率为 **93%**（该覆盖率口径不包含 `app.py`）。CI 会在 Python 3.9 与 3.12 上重新运行核心测试，并验证中英文界面、语言切换状态保持和完整 Streamlit 自动化旅程。

测试直接验证：每日研究会自动执行证据门禁与公司/域名去重；CRM 合格项会经内部策略授权进入 Mock，异常项被阻止或转交人工，系统性风险和退订会在首个 Mock 前失败关闭；通用安全核心仍验证未经批准不得越过其人工审批边界、计划修改会使旧批准失效；真实/未声明 Adapter 被拒绝、日志中的邮箱和电话被脱敏、重复运行保持幂等、部分失败可恢复，以及完整图形旅程的事件均为 `external_effect=none`。

```bash
python -m pip install -e ".[dev,demo]"
pytest --cov=export_sales_copilot --cov-report=term-missing
```

## 路线图

路线图表达方向，不是日期或功能承诺。

- [x] No-key 合成数据演示
- [x] 自动策略门禁与异常人工接管的两条离线合成 workflow
- [x] Dry-run 与明确批准的通用安全核心 Mock 路径
- [x] 十模块产品地图、四条参考旅程与平台边界文档
- [x] 可复现的安全评测样例与失败关闭测试
- [ ] 通用 CSV / JSON 导入导出约定
- [ ] Adapter SDK 与权限能力声明
- [x] 可选 OpenAI provider（不改变默认离线模式）
- [ ] 经安全审查的 CRM、邮箱与电商 Adapter 原型
- [x] 恢复、幂等与审计导出示例

## 参与贡献

欢迎贡献：

- 新的**合成**旅程、策略、评测或 Mock Adapter；
- 更清楚的文档、翻译、无障碍改进和演示；
- 能证明策略门禁、异常接管、失败关闭或高风险审批不变量的测试；
- 合规、隐私、安全与跨文化外贸实践建议。

请勿提交任何客户数据、公司机密、Cookie、Token、账号导出或可能违反第三方平台条款的实现。开始前阅读 [CONTRIBUTING.md](CONTRIBUTING.md)。

## 目录结构

```text
open-export-sales-copilot/
├── README.md / README.en.md       # 中文入口与英文说明
├── app.py                         # 可选本地 Streamlit 演示
├── src/export_sales_copilot/      # CLI、核心、模块与两条离线工作流
├── skills/                        # 可移植的公开技能样例
├── examples/synthetic/            # 纯虚构输入与预期输出
├── labs/commerce-ops/             # 隔离的电商运营实验区
├── tests/                         # 安全不变量与行为测试
├── docs/                          # 架构、旅程、平台与资产
├── RESPONSIBLE_USE.md             # 负责任使用边界
├── SECURITY.md                    # 安全报告方式
└── pyproject.toml                 # Python 包与可选依赖
```

## 平台声明

Open Export Sales Copilot 是独立开源社区项目，与 OpenAI、LinkedIn、Google、Meta、Facebook、Instagram、Feishu/Lark、Alibaba Cloud/Aliyun、Shopify、GitHub、Google Chrome、Microsoft 或其他被提及的平台**不存在隶属、认可、赞助或合作关系**。名称仅用于说明互操作背景或未来 Adapter 候选；各商标归其权利人所有。

使用任何第三方平台时，你有责任遵守其条款、API 政策、隐私要求、反垃圾规则和当地法律。

## 许可证

项目以 [Apache License 2.0](LICENSE) 发布。第三方服务仍受各自条款约束。
