# 文档导航

Open Export Sales Copilot 的公开文档全部使用合成示例，并把当前能力、架构背景和未来候选明确分开。建议先从两条核心业务链路理解项目：**每日定向找客户自动化**已有可自动运行的离线合成 workflow；**策略门禁式 CRM 自动营销**已有自动 prepare → policy gate → Mock execute → audit/resume 的完整本地合成链路。正常项自动流转，异常阻止或人工接管；两者均不包含 scheduler、实时发现、真实平台连接或外发。

| 文档 | 内容 |
|---|---|
| [快速开始](quickstart.md) | 小白启动器、CLI、源码运行、依赖与排错 |
| [架构](architecture.md) | 十模块产品地图、三个 Harness、Adapter 契约、恢复与威胁边界 |
| [四条旅程](journeys.md) | 两条可运行离线 workflow 与两条参考旅程；Streamlit 当前实现其中一条交互旅程 |
| [平台状态](platforms.md) | 两条核心链路中的平台位置、公开可运行能力、架构说明与未来 Adapter 候选 |
| [负责任使用](../RESPONSIBLE_USE.md) | 允许、需审查、禁止的使用方式与审批规范 |
| [安全政策](../SECURITY.md) | 漏洞报告与安全处理 |
| [贡献指南](../CONTRIBUTING.md) | 如何提交无秘密、无真实数据的贡献 |
| [变更记录](../CHANGELOG.md) | 版本与安全边界变化 |

## 两张公开视觉

- [产品流程 Hero](assets/hero.svg)：展示输入 → 自动决策 → 策略门禁 → Mock 结果 → 审计；正常项自动继续，异常才人工接管。
- [平台状态图](assets/platform-map.svg)：平台全景不等于公开版已连接。

所有视觉均为本项目原创纯 SVG，不使用第三方 Logo。
