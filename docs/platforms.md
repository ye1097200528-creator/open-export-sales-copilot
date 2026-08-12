# 平台状态与互操作边界

![平台状态图](assets/platform-map.svg)

本项目来自真实外贸工作中对多工具协作的观察，但公开仓库只发布通用架构、合成数据和安全 Mock 演示。平台名称用于说明上下文，不表示隶属、认可、合作，也不表示已经集成。

## 状态定义

- **A · 公开版可运行**：当前公共项目可以在本地复现的能力。
- **B · 真实工作中使用 / 公开版仅架构说明**：用于解释工作背景；没有公开账号连接或网络写入。
- **C · 未来 Adapter 候选**：可能研究的扩展方向；不是当前功能、发布日期或交付承诺。

## A · 公开版可运行

| 工具/格式 | 公开用途 | 边界 |
|---|---|---|
| Python | CLI、规则、状态和 Mock 演示 | 默认离线 |
| Streamlit | 可选本地图形界面 | 只展示合成数据与 Mock 路径 |
| Markdown / JSON | 文档、合成输入、本地输出与可审阅 payload | 不应包含真实客户或秘密；CSV 约定尚未实现 |
| GitHub | 源码、Issue、PR 和公共协作 | 不把 GitHub 当作秘密存储 |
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
4. 写操作需要绑定具体参数的人工批准；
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
