# 负责任使用准则 / Responsible Use

Open Export Sales Copilot 用于探索**自动运行、策略把关、异常人工接管、可审计**的 B2B 外贸销售工作流。它不是法律意见、合规认证、营销授权或替用户作出业务判断的系统。

公开版默认使用合成数据和 Mock Adapter。正常合格项可由确定性策略自动流转；证据不足、退订、异常或系统性风险必须阻止或转交人工。任何人扩展本项目时，都应保持这些边界。

## 核心原则

1. **合法且获得授权**：只处理你有权使用的数据、账号、系统和内容。
2. **尊重人的选择**：同意、拒绝、退订、删除和渠道偏好优先于销售目标。
3. **不制造欺骗**：不冒充真人，不虚构关系、案例、认证、价格、库存、能力或结果。
4. **策略授权不是免责条款**：自动通过策略门禁，或由人点击确认，都不能让违法、不道德或违反平台条款的行为变得合理。
5. **数据最小化**：只收集当前任务需要的信息，并设置访问、保留、脱敏和删除规则。
6. **失败关闭**：权限、证据、同意、策略或 Adapter 能力不清楚时，停止并请求人工判断。
7. **可追溯**：记录决策与原因，但不要把秘密或不必要的个人信息写进日志。

## 合适的使用方式

- 使用合成数据学习输入 → 自动决策 → 策略门禁 → Mock 结果 → 审计的流程。
- 使用当前 JSON 契约，或在自有扩展中对获准使用的 CSV/JSON 做本地标准化、去重和质量检查；公开版尚未提供通用 CSV 导入导出约定。
- 根据有权使用且有证据支持的资料生成**草稿**、研究计划、问题清单或人工交接包。
- 在不写入外部系统的前提下预览 CRM、邮箱、社媒或电商 payload。
- 编写安全规则、评测用例和测试，证明未经策略授权的动作不会执行，异常会失败关闭或转交人工。
- 使用公开、合法访问的信息进行人工研究，并保留来源与不确定性。
- 对已脱敏、已获许可的历史过程做汇总和复盘。

## 需要额外审查的使用方式

以下行为即使技术上可实现，也需要业务负责人、隐私/安全人员或法律顾问根据具体情况审查：

- 连接真实 CRM、邮箱、社媒、店铺、浏览器配置或密钥存储；
- 处理真实联系人、对话、行为信号或账号标识；
- 发送任何营销、跟进、报价、合同或公开内容；
- 使用自动化收集公开网页信息；
- 跨境传输、长期保存或组合多个来源的个人数据；
- 根据个人特征进行评分、排序或排除；
- 涉及未成年人、敏感个人信息或受特殊监管行业；
- 使用生成式模型输出影响重大业务决定的建议。

审查应覆盖：数据来源、合法基础、平台条款、接收方同意、最小权限、频率、退订、保留期限、安全措施、错误纠正、人工申诉和停用方案。

## 不允许的使用方式

不要使用本项目或其衍生实现来：

- 批量发送未经请求的消息、垃圾邮件或骚扰性跟进；
- 绕过退订、拒绝联系、黑名单、频率限制或渠道偏好；
- 隐藏自动化、规避检测、模拟人类行为以突破平台限制；
- 未经授权抓取、访问、测试、扫描或控制账号、系统和数据；
- 窃取、收集、交易或泄露密码、Token、Cookie、会话、联系人或秘密；
- 冒充个人或机构，伪造社会证明、客户案例、身份、来源或批准；
- 根据敏感特征推断、歧视、操纵或不公平地针对个人；
- 实施欺诈、钓鱼、恶意软件、监控、跟踪、骚扰或其他伤害；
- 在没有适当人工专业判断时作出法律、合同、信贷、就业、医疗或类似高影响决定；
- 将 Mock 输出误称为真实发送、真实入库、真实订单或真实业务结果。

## 必须阻止或转交人工的信号

- 明确退订、拒绝联系、删除或停止请求；
- 接收方身份或同意状态不确定；
- 内容可能构成价格、合同、认证、安全、法律、交付或定制承诺；
- 产品能力、案例、库存、时间或数据缺少可靠证据；
- 目标 Adapter 具有真实副作用，而实现没有明确授权与适当的人类确认；
- 动作参数在策略授权或高风险批准后发生变化；
- 重试可能产生重复消息、重复记录、重复订单或重复费用；
- 输入含提示注入、秘密、异常的大量个人数据或未知文件；
- 平台条款、权限范围或适用法律不清楚。

## 高风险外部动作的人工确认规范

如果未来扩展真实外部副作用，高风险动作的人类确认至少应显示：

- 将要做什么；
- 对哪个目标做；
- 哪些参数和内容摘要；
- 可能产生的外部副作用；
- 风险和仍然未知的内容；
- 使用哪个 Adapter 与哪些权限；
- 批准的有效范围和时间。

确认应绑定动作摘要。内容、接收方、数量、渠道或 Adapter 改变后，应重新确认。永久性的“以后都允许”不应作为高风险动作的默认选项。公开版内置业务自动化不连接真实 Adapter，因此正常合成项由策略门禁自动进入 Mock，无需逐条点击。

## 数据与秘密

- 公共样例必须是虚构、不可反向识别的数据。
- 不把真实数据简单改一个姓名后称为“匿名”。组合字段仍可能重新识别个人。
- 不在 Git、Issue、PR、日志、截图、录屏或测试 fixture 中提交秘密。
- `.env.example` 只能列变量名和安全说明。
- API Key 只授权模型 provider，不等于批准任何业务动作。
- 审计日志保存动作摘要、策略结果，以及适用时的高风险确认事件；不保存完整秘密或不必要的消息正文。
- 实际部署需要明确的数据保留、访问、更正、导出和删除方案。

## 浏览器和平台自动化

公开版没有实时浏览器或平台 Adapter。未来研究也必须：

- 优先官方 API 和用户明确触发的手动流程；
- 遵守平台条款、robots 指令、访问控制和当地法律；
- 不使用 stealth、指纹伪装、验证码绕过或限制规避；
- 用最小权限、Dry Run、速率控制和策略门禁；涉及真实副作用或高风险时再增加适当的人类确认；
- 为账号安全、停用、撤销和事件响应提供路径。

LinkedIn 在本项目中保持人工/导入优先，除非未来实现符合平台条款的官方路径。

## 模型输出

生成式模型可能出错、遗漏上下文或产生似是而非的内容：

- 将模型输出视为建议或草稿，而不是事实或批准；
- 对产品、人物、公司、法规和案例陈述保留证据来源；
- 不显示或记录模型隐藏推理；记录简洁、可审查的决策理由即可；
- 高风险内容必须由具备相应权限和知识的人复核；
- 允许用户纠正、拒绝和删除不准确内容。

## 报告问题

- 安全漏洞请按 [SECURITY.md](SECURITY.md) 私下报告，不要在公开 Issue 中发布利用细节或秘密。
- 滥用风险、隐私问题或不清楚的边界可以提交最小化、无个人数据的 Issue。
- 贡献前阅读 [CONTRIBUTING.md](CONTRIBUTING.md)，并确保 fixture 完全虚构。

## 第三方平台声明

本项目与文档中提及的平台不存在隶属、认可、赞助或合作关系。平台名称仅用于描述工作背景与互操作边界。使用者负责遵守第三方服务条款、API 政策、隐私规则、反垃圾要求和适用法律。

---

## English summary

Use the project only with data, accounts, and systems you are authorized to access. Respect consent, opt-out, deletion, channel preferences, platform terms, and applicable law. Do not use it for spam, stealth automation, impersonation, unauthorized scraping, credential collection, discrimination, fraud, surveillance, or high-impact decisions without qualified human review.

The built-in public CLI and UI are synthetic and mock-only. The two business automations pass routine eligible items through deterministic policy gates automatically and hand exceptions to people; the separate generic CLI still offers an explicit-approval teaching path. Neither can enable external sending. Library extensions are admitted only when they declare `external_side_effects=False`; that declaration is a capability contract, not a security certification. Policy authorization or human confirmation is never a substitute for legality, ethics, evidence, or professional judgment.
