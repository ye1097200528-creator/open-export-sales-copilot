# 快速开始

本页只介绍公开版。所有示例使用合成数据；默认不执行，批准后也只调用本地 Mock Adapter。

[返回 README](../README.md) · [English README](../README.en.md) · [负责任使用](../RESPONSIBLE_USE.md)

## 先选你的入口

| 你是谁 | 推荐入口 | 你会得到什么 |
|---|---|---|
| 第一次接触命令行 | macOS/Windows 本地启动器 | 可视化理解输入、决策、批准、Mock 结果和审计 |
| 想快速验证机制 | `export-sales-copilot demo` | 终端中的 Dry Run 计划 |
| 开发者或贡献者 | 源码安装 + `pytest` | 可修改、测试的本地项目 |

## 小白：运行图形演示

### macOS

在 Finder 中双击 `launch_demo.command`。如果更习惯终端：

```bash
./launch_demo.command
```

### Windows

在资源管理器中双击 `launch_demo.bat`。

启动器会在本机启动 Streamlit。首次运行通常需要联网从 Python 包索引下载 Streamlit 等演示依赖；应用启动后不会登录邮箱、CRM、社交平台或店铺，也不需要 OpenAI API Key。

## 命令行：先 Dry Run

安装项目后：

```bash
export-sales-copilot demo
```

预期过程：

```text
1. 载入虚构输入
2. 标准化为本地任务
3. 执行策略与风险检查
4. 生成待审批预览
5. 停止，不执行
```

如果你希望在一次新的合成演示运行中观察批准分支：

```bash
export-sales-copilot demo --approve
```

预期过程：

```text
1. 使用同一套虚构输入重新生成本次计划
2. 记录绑定本次 `plan_hash` 与全部动作 ID 的明确批准
3. 调用 Mock Adapter
4. 生成本地模拟结果
5. 追加审计事件
```

`--approve` 不会读取或复用上一次命令的计划。即使使用它，内置 CLI 也不会发送邮件、社媒消息或写入外部 CRM/店铺。

## 开发者：从源码运行

```bash
git clone https://github.com/ye1097200528-creator/open-export-sales-copilot.git
cd open-export-sales-copilot
python -m pip install -e .
export-sales-copilot demo
```

不安装包：

```bash
PYTHONPATH=src python -m export_sales_copilot.cli demo
```

图形界面：

```bash
python -m pip install -e ".[demo]"
streamlit run app.py
```

界面默认使用简体中文。侧边栏的 `中文 / English` 可随时切换完整界面语言；已经完成的阶段、策略结果和审计记录不会因切换语言而重置。

测试：

```bash
python -m pip install -e ".[dev]"
pytest
```

## 可选依赖

- 基础 CLI 没有运行时第三方依赖。
- `demo` extra 安装 Streamlit，只用于本地图形界面。
- `dev` extra 安装测试工具。
- `openai` extra 是可选 provider 依赖；当前需要从 Python library API 显式使用，只生成触达草稿或回复文本，不改变默认离线行为，也不赋予外部发送能力。
- 当前提供 Markdown 文档、JSON 合成样例和 JSON 输出；通用 CSV 导入导出约定尚未实现。
- Node.js、Playwright、Chrome 自动化、CRM、邮箱、社媒和店铺账号均不是 no-key demo 的依赖。

## 排错原则

1. 先确认 Python 版本为 3.9 或更高。
2. 图形界面打不开时，先运行 CLI；CLI 是最小验证路径。
3. 没有 API Key 是正常状态；no-key demo 不应要求它。
4. 如果程序要求社交平台、邮箱、CRM 或店铺登录，请停止并提交 Issue；这不属于公开演示的预期行为。
5. 不要把真实数据复制到合成样例目录来“排错”。使用新的虚构最小案例。
