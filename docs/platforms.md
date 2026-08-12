# 平台状态与互操作边界

![平台状态图](assets/platform-map.svg)

本项目来自真实外贸工作中对多工具协作的观察，但公开仓库只发布通用架构、合成数据和安全 Mock 演示。平台名称用于说明上下文，不表示隶属、认可、合作，也不表示已经集成。

这些业务角色来自 Bella 的一线外贸工作经验；Codex 协助将其整理为可运行、可测试和可维护的公共实现。文档不包含真实账号连接、客户名单、私有筛选规则、阈值或内部话术。

## 状态定义

- **A · 公开版可运行**：当前公共项目可以在本地复现的能力。
- **B · 真实工作中使用 / 公开版仅架构说明**：用于解释工作背景；没有公开账号连接或网络写入。
- **C · 未来 Adapter 候选**：可能研究的扩展方向；不是当前功能、发布日期或交付承诺。

## 两条核心链路中的平台位置

**每日定向找客户自动化**已有可自动运行的离线合成 workflow；**策略门禁式 CRM 自动营销**已有完整本地合成队列的 prepare → policy gate → Mock execute → audit/resume。正常合格项无需逐条人工批准，异常会被阻止或转交人工。外部平台连接仍只属于架构说明或未来候选。

| 业务阶段 | 平台与工具 | 在链路中的角色 | 当前公开状态 |
|---|---|---|---|
| 目标公司研究 | Google/公开网页、LinkedIn、Chrome、Playwright | 私人每日自动化的真实背景；公开版只接收合成或已导入信号 | 无 scheduler、登录、实时抓取、自动互动或发现 Connector |
| 判断与清洗 | Python、Community Radar、Prospect Hunter、Lead Intake | 自动执行证据门禁、去重、分组并隔离异常 | `DailyTargetAccountAutomation` 可离线运行；不自动发现真实联系人 |
| CRM 工作台 | Feishu Bitable CRM、CRM Follow-up | 承接候选记录、下一步和跟进状态 | `PolicyGatedCRMMarketingAutomation` 可自动运行合成队列；不写入真实 Feishu CRM |
| 草稿与对话 | ChatGPT Work、可选 OpenAI API、Outreach Copilot、Conversation Desk | 研究协作背景，以及触达草稿或回复文本生成 | OpenAI provider 仅为 library API；ChatGPT Work 不作为运行依赖 |
| 渠道交接 | Aliyun Mail、Meta Business Suite、Facebook Messenger、Instagram | 邮件与社媒跟进的目标渠道背景 | 仅架构说明；不读取、不发送、不发布 |
| 策略与审计 | Streamlit、Python、GitHub | 自动策略门禁、异常人工接管、本地 Mock 结果和可复现协作 | 公开版可运行；GitHub 不用于保存秘密或客户数据 |

私人工作流按每日节奏自动运行，当前公开仓库没有 scheduler；公开版“自动营销”会自动处理合成队列并只执行 Mock，当前没有实时研究、营销发送或真实 CRM 写入 Adapter。

## A · 公开版可运行

| 工具/格式 | 公开用途 | 边界 |
|---|---|---|
| Python | CLI、规则、状态、两条离线业务工作流和 Mock 演示 | 默认离线 |
| Streamlit | 可选本地图形界面 | 只展示合成数据与 Mock 路径 |
| Markdown / JSON | 文档、合成输入、本地输出与可审阅 payload | 不应包含真实客户或秘密；CSV 约定尚未实现 |
| GitHub | 源码、Issue、PR 和公共协作 | 不把 GitHub 当作秘密存储 |
| 两条 Python workflows | 每日研究自动化；策略门禁式 CRM 自动营销 | 只处理合成/已导入输入并执行 Mock；没有 scheduler、实时发现或外部 Connector |
| Mock Adapters | 模拟外部结果 | 没有网络写入能力 |
| OpenAI API（可选，library API） | 使用用户自己的 Key 生成触达草稿或回复文本 | 不直接外发，不改变审批与内置 Mock 执行边界 |

可选 OpenAI provider 当前通过 Python library API 使用，采用显式安装、延迟加载、用户自有凭据与 [OpenAI Responses API](https://developers.openai.com/api/docs/quickstart/)。它实现触达草稿与回复文本生成；使用者必须明确设置自己项目可用的 `OPENAI_MODEL`，仓库不硬编码模型名称。它不能绕过审批，也不具备邮箱、社媒、CRM 或店铺写入能力。默认仍是无需 Key 的确定性本地 provider。

## B · 真实工作中使用 / 公开版仅架构说明

| 平台/工具 | 架构中的角色 | 公开版状态 |
|---|---|---|
| ChatGPT Work | 工作空间内的研究、写作与协作背景 | 不作为运行依赖 |
| Codex | 项目构建、维护和可复现工程工作背景 | 不作为业务运行依赖 |
| LinkedIn | 公开研究、人工互动和线索来源背景 | 不登录、不抓取、不自动互动 |
| Google / 公开网页 | 公开资料研究背景 | 不包含实时浏览器研究实现 |
| Meta Business Suite | 社媒运营工作背景 | 不连接账号 |
| Facebook Messenger | 收件箱与会话背景 | 不读取或发送消息 |
| Instagram | 内容和会话背景 | 不读取、发布或互动 |
| Feishu Bitable CRM | 结构化线索与跟进背景 | 只展示通用 Mock payload |
| Aliyun Mail SMTP/IMAP | 邮箱发送与收件背景 | 不包含凭据或实时连接 |
| Shopify | 目录与电商运营背景 | Commerce Ops Lab 不写真实店铺 |
| Chrome | 人工网页工作背景、本地 UI 查看器 | 不包含浏览器配置或会话 |
| Playwright | 浏览器自动化技术背景 | no-key demo 不依赖、不运行 |
| Node.js | 浏览器/连接器工具链背景 | no-key demo 不依赖 |
| macOS Keychain | 本地秘密管理的安全参考 | 不读取用户 Keychain |

## C · 未来 Adapter 候选

候选方向包括：

- 通用 CSV 导入导出约定；
- Feishu Bitable 的最小权限、Dry Run 优先 Adapter；
- Aliyun Mail 的草稿/预览优先 Adapter；
- Shopify 的目录 payload 验证与显式批准写入；
- Meta inbox 的只读导入与人工回复交接；
- macOS Keychain 的最小秘密引用；
- Chrome + Playwright 的合规公开网页研究；

候选只有在同时满足以下条件时才应进入实现：

1. 有官方、合规、稳定的接入方式；
2. 能声明精确权限和副作用；
3. 支持 Dry Run 或等价预览；
4. 写操作必须经过明确的策略能力门；高风险或真实副作用场景需要绑定具体参数的人工批准；
5. 有幂等、防重复、超时和部分失败语义；
6. 日志可以脱敏且不泄露秘密；
7. 有安全测试、威胁模型和撤销/停用路径。

### LinkedIn 特别说明

LinkedIn 在公开项目中保持**人工/导入优先**。架构不会以规避检测、模拟人类行为、隐藏自动化或绕过平台限制为目标。除非未来存在并实现符合平台条款的官方接入路径，否则不承诺自动 Adapter。

## 凭据原则

- 不在仓库、样例、截图、日志或 Issue 中保存 API Key、密码、Token、Cookie、OAuth 文件或浏览器会话。
- `.env.example` 只能提供变量名称和安全说明，不能包含可用秘密。
- 未来本地秘密引用可以评估 macOS Keychain 或等价系统存储，但不得把秘密复制进审计事件。
- Provider Key 只授权对应 provider；它不代表用户批准任何业务动作。

## 平台无隶属声明

Open Export Sales Copilot 是独立开源社区项目，与上述平台不存在隶属、认可、赞助或合作关系。各商标归其权利人所有。使用者必须自行遵守第三方条款、API 政策、隐私规则、反垃圾要求和适用法律。
