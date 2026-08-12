<p align="center">
  <strong>简体中文</strong> · <a href="README.en.md">English</a>
</p>

# Open Export Sales Copilot

[![CI](https://github.com/ye1097200528-creator/open-export-sales-copilot/actions/workflows/ci.yml/badge.svg)](https://github.com/ye1097200528-creator/open-export-sales-copilot/actions/workflows/ci.yml)
![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3776AB)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-0f766e.svg)](LICENSE)

> 面向外贸业务员、独立开发者和销售运营人员：把零散的研究、线索、跟进与复盘，变成**先预览、再批准、可恢复、可审计**的本地工作流。

公开版提供一个无需账号、无需 API Key、不会发送消息或写入外部系统的合成数据演示。它不是自动 SDR，也不是另一个 CRM；它展示的是如何让 AI 辅助的销售操作保留人的判断权。

![Open Export Sales Copilot：输入、决策、人工批准、本地模拟结果与审计](docs/assets/hero.svg)

![合成数据 Streamlit 产品界面：安全工作区、平台全景与人工审批核心](docs/assets/demo.png)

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

![公开版可运行、真实工作架构说明与未来适配器的平台状态图](docs/assets/platform-map.svg)

## 你会看到什么

演示把一次操作拆成五个可检查阶段：

```text
虚构输入 → 决策与风险检查 → 人工批准/拒绝 → 本地 Mock 结果 → 审计记录
```

它希望带来的不是“更多自动发送”，而是这些业务结果：

- **发送前看见后果**：先显示接收方、内容摘要、风险与目标 Adapter。
- **把判断留给人**：涉及外部副作用的动作必须经过明确批准。
- **失败后能继续**：状态与事件可保存，重复运行不应制造重复动作。
- **说得清发生了什么**：决策、时间、动作摘要与结果进入审计轨迹；批准记录另行绑定计划摘要与全部动作 ID。
- **换平台不换安全原则**：平台连接被隔离为 Adapter；策略与流程不依赖某一家供应商。
- **用合成数据学习**：首次体验不需要真实客户、账号、Cookie、Token 或公司资料。

## 小白一键体验

### 图形界面

先下载或克隆项目，然后：

- **macOS**：双击 `launch_demo.command`，或在终端运行 `./launch_demo.command`。
- **Windows**：双击 `launch_demo.bat`。

启动器只打开本地 Streamlit 演示。演示使用虚构数据和 Mock Adapter，不需要 API Key；首次运行通常需要联网下载 Streamlit 等演示依赖，应用本身不会连接业务平台。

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

### 2. 审批 Harness：高风险动作不越过人

```mermaid
flowchart LR
    A[动作预览] --> B{是否存在外部副作用}
    B -->|否| C[保留为草稿或计划]
    B -->|是| D[人工审批点]
    D -->|批准| E[记录 plan hash 与动作 IDs]
    D -->|修改| F[返回计划]
    D -->|拒绝| G[结束并审计]
```

### 3. 执行 Harness：内置演示只允许 Mock

```mermaid
flowchart LR
    A[批准记录] --> B{Adapter 类型}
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

## 四条参考旅程

以下四条是文档化的参考旅程；Streamlit 当前提供并测试其中 **1 条**完整交互旅程。

1. **内容与社区准备**：Content Studio → Community Radar → 人工选择 → 本地草稿包。
2. **潜客研究与线索入库**：Prospect Hunter → Lead Intake → CRM Follow-up → Mock 记录。
3. **收件箱与安全触达**：Social Inbox → Conversation Desk → Outreach Copilot → 人工批准或交接。
4. **复盘与电商实验**：CRM Follow-up / Conversation Desk → Insight Engine → Commerce Ops Lab。

旅程的逐步输入、决策点和输出见 [docs/journeys.md](docs/journeys.md)。

## 平台与工具全景

本项目公开说明的工具与平台包括：ChatGPT Work、Codex、OpenAI API、LinkedIn、Google/公开网页、Meta Business Suite、Facebook Messenger、Instagram、Feishu Bitable CRM、Aliyun Mail SMTP/IMAP、Shopify、GitHub、Chrome、Playwright、Python、Node.js、Streamlit、Markdown/JSON，以及路线图中的 CSV 与 macOS Keychain。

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

- 未经明确批准，不进入执行阶段。
- 内置 CLI 与 Streamlit 即使明确批准，也只调用 Mock Adapter；库扩展只能接收显式声明无外部副作用的 Adapter。
- 不包含真实客户、联系人、消息、账号、内部 ID、价格、话术或业务阈值。
- 不保存或提交 Token、Cookie、密码、浏览器会话、OAuth 文件或 `.env`。
- 不提供隐蔽抓取、规避平台限制、自动群发或绕过同意机制的能力。
- 退订、拒绝联系、缺少证据、法律/合同/价格承诺等信号应阻止自动动作或转交人工。
- 浏览器研究只能面向有权访问的公开信息，并受网站条款、robots 指令和适用法律约束。
- 日志应最小化个人数据，并允许脱敏、保留期限和删除策略。

使用前请阅读 [RESPONSIBLE_USE.md](RESPONSIBLE_USE.md) 与 [SECURITY.md](SECURITY.md)。

## 可验证的安全证据

v0.1.0 的本地发布检查包含 **45 项自动测试**；`src/export_sales_copilot` Python 包的语句覆盖率为 **92%**（该覆盖率口径不包含 `app.py`）。CI 会在 Python 3.9 与 3.12 上重新运行核心测试和一条完整 Streamlit 交互旅程。

测试直接验证：未经批准不得执行、计划被修改后原批准失效、退订阻止动作、真实/未声明 Adapter 被拒绝、日志中的邮箱和电话被脱敏、重复运行保持幂等、部分失败可恢复，以及完整图形旅程的 9 条事件均为 `external_effect=none`。

```bash
python -m pip install -e ".[dev,demo]"
pytest --cov=export_sales_copilot --cov-report=term-missing
```

## 路线图

路线图表达方向，不是日期或功能承诺。

- [x] No-key 合成数据演示
- [x] Dry-run 与明确批准的 Mock 路径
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
- 能证明“未批准不得执行”的测试；
- 合规、隐私、安全与跨文化外贸实践建议。

请勿提交任何客户数据、公司机密、Cookie、Token、账号导出或可能违反第三方平台条款的实现。开始前阅读 [CONTRIBUTING.md](CONTRIBUTING.md)。

## 目录结构

```text
open-export-sales-copilot/
├── README.md / README.en.md       # 中文入口与英文说明
├── app.py                         # 可选本地 Streamlit 演示
├── src/export_sales_copilot/      # CLI、核心与模块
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
