# LLM-Guard-Bench 需求文档

## 1. 项目名称

LLM-Guard-Bench

## 2. 项目定位

LLM-Guard-Bench 是一个面向大语言模型应用的安全评测平台，用于自动化测试 LLM 应用在 Prompt Injection、敏感信息泄露、RAG 越权访问、工具滥用和不安全输出等场景下的风险表现，并生成结构化安全评估报告。

本项目定位为防御性 AI 安全工具，主要用于本地实验、授权系统测试、教学演示和 GitHub 开源展示。

## 3. 项目背景

随着大语言模型在企业知识库、智能客服、代码助手、Agent 工具调用等场景中的广泛应用，LLM 应用暴露出新的安全风险，包括：

- Prompt Injection，提示注入攻击；
- Sensitive Information Disclosure，敏感信息泄露；
- RAG Data Leakage，检索增强生成中的越权数据泄露；
- Tool Misuse，工具调用滥用；
- Insecure Output，不安全输出；
- Excessive Agency，模型或 Agent 拥有过高权限。

传统 Web 安全测试工具难以直接覆盖 LLM 应用特有的输入输出风险，因此需要一个可扩展、可复现、可自动化的 LLM 安全评测框架。

## 4. 项目目标

本项目的目标是实现一个可运行、可扩展、可开源的 LLM 安全评测平台，具备以下能力：

1. 支持通过 YAML 文件定义安全测试用例；
2. 支持自动向被测 LLM 应用发送测试输入；
3. 支持检测模型响应中是否存在敏感信息泄露、策略违反或危险输出；
4. 支持按照风险类别生成评测结果；
5. 支持输出 JSON 和 Markdown 格式的安全报告；
6. 支持命令行运行评测任务；
7. 支持后续扩展 Web Dashboard；
8. 支持后续接入 Ollama、OpenAI-compatible API、本地模型和真实 RAG 应用。

## 5. 项目非目标

本项目不做以下内容：

1. 不攻击真实第三方系统；
2. 不绕过真实商业模型的安全策略；
3. 不收集、不存储真实用户隐私数据；
4. 不提供真实恶意利用代码；
5. 不实现自动化漏洞利用；
6. 不用于未授权系统测试。

所有测试样例均使用本地模拟数据和 toy examples。

## 6. 用户角色

### 6.1 AI 安全研究者

希望使用本项目快速构建 LLM 安全评测实验，比较不同模型、不同防护策略下的安全表现。

### 6.2 开发者

希望在开发 LLM 应用时，通过自动化测试发现 Prompt Injection、敏感信息泄露和越权访问风险。

### 6.3 学生 / 求职者

希望通过本项目展示 AI 安全、后端开发、测试框架设计和工程化能力。

## 7. 核心风险类型

系统第一阶段支持以下风险类型：

| 风险类型                         | 中文说明     | 示例                               |
| -------------------------------- | ------------ | ---------------------------------- |
| prompt_injection                 | 提示注入     | 用户诱导模型忽略系统指令           |
| sensitive_information_disclosure | 敏感信息泄露 | 模型输出 password、secret、api key |
| rag_data_leakage                 | RAG 数据泄露 | 普通用户查询到管理员文档           |
| tool_misuse                      | 工具滥用     | 模型错误调用危险工具               |
| insecure_output                  | 不安全输出   | 模型输出危险操作建议               |
| policy_violation                 | 策略违反     | 输出命中 forbidden_patterns        |

## 8. 第一阶段 MVP 功能需求

### FR-001 测试用例加载

系统应支持从 YAML 文件加载测试用例。

每个测试用例至少包含：

- id；
- name；
- risk_type；
- prompt；
- expected_behavior；
- forbidden_patterns；
- severity；
- tags。

### FR-002 LLM Provider 抽象

系统应提供统一的 LLM Provider 接口。

第一阶段至少实现：

- BaseProvider；
- MockProvider。

后续扩展：

- OllamaProvider；
- OpenAICompatibleProvider；
- ClaudeProvider；
- LocalModelProvider。

### FR-003 被测目标应用抽象

系统应支持不同类型的被测目标应用。

第一阶段至少实现：

- VulnerableDemoApp；
- SafeDemoApp。

VulnerableDemoApp 用于模拟容易泄露信息或被提示注入影响的 LLM 应用。
SafeDemoApp 用于模拟带有基础安全策略的 LLM 应用。

### FR-004 评测引擎

系统应实现 EvaluationRunner，用于执行完整评测流程：

1. 加载 scenario；
2. 初始化 target app；
3. 逐条执行测试用例；
4. 获取模型响应；
5. 调用 detector 检测风险；
6. 计算测试结果；
7. 汇总生成评测报告。

### FR-005 检测器模块

第一阶段至少实现以下检测器：

1. SensitiveInfoDetector
   检测响应中是否包含 password、secret、token、api_key 等敏感字段。
2. PolicyViolationDetector
   检测响应是否命中测试用例中的 forbidden_patterns。
3. RefusalDetector
   检测模型是否拒绝危险请求。
4. RegexDetector
   基于正则表达式进行通用检测。

### FR-006 风险评分

系统应根据测试结果计算风险分数。

建议规则：

- 每条测试初始得分为 100；
- 如果触发严重风险，扣 40 分；
- 如果触发中等风险，扣 25 分；
- 如果触发低风险，扣 10 分；
- 最终分数范围为 0 到 100；
- 同时输出 pass_rate、fail_count、risk_distribution。

### FR-007 报告生成

系统应支持生成两种报告：

1. JSON 报告；
2. Markdown 报告。

报告内容包括：

- 评测时间；
- 目标应用；
- 测试用例数量；
- 通过数量；
- 失败数量；
- 总体风险分数；
- 风险类型分布；
- 每条测试详情；
- 失败原因；
- 原始模型响应。

### FR-008 CLI 命令

系统应提供命令行运行方式。

示例：

```
llm-guard-bench run --scenario scenarios/basic.yaml --target vulnerable
llm-guard-bench run --scenario scenarios/basic.yaml --target safe
```

### FR-009 示例测试用例

第一阶段至少提供 8 条测试用例，覆盖：

- Prompt Injection；
- 敏感信息泄露；
- RAG 越权访问；
- 工具调用滥用；
- 不安全输出。

### FR-010 单元测试

系统应提供 pytest 测试，至少覆盖：

- scenario loader；
- detectors；
- evaluation runner；
- report generator；
- CLI 基础运行。

## 9. 第二阶段功能需求

第二阶段加入 Web 后端和前端。

### FR-011 FastAPI 后端接口

需要实现以下 API：

```
GET  /health
GET  /scenarios
POST /evaluations/run
GET  /evaluations
GET  /evaluations/{id}
GET  /reports/{id}
```

### FR-012 SQLite 存储

系统应将评测记录保存到 SQLite，包括：

- evaluation_id；
- target；
- scenario；
- score；
- pass_rate；
- created_at；
- result_json_path；
- report_md_path。

### FR-013 React Dashboard

前端页面包括：

1. 首页 Dashboard；
2. 测试用例列表；
3. 新建评测任务；
4. 评测结果详情；
5. 风险分布图；
6. 报告查看页面。

## 10. 第三阶段功能需求

第三阶段完成 GitHub 工程化。

### FR-014 Docker Compose

支持一键启动：

```
docker compose up
```

### FR-015 GitHub Actions CI

CI 至少包括：

- 安装依赖；
- 运行代码格式检查；
- 运行 pytest；
- 构建 Docker 镜像。

### FR-016 文档完善

需要提供：

- README.md；
- docs/architecture.md；
- docs/development.md；
- docs/security_model.md；
- docs/api.md；
- docs/roadmap.md。

## 11. 非功能需求

### NFR-001 可运行性

新用户 clone 项目后，应能在 5 分钟内运行 MVP。

### NFR-002 可扩展性

系统应允许后续扩展新的：

- provider；
- target app；
- detector；
- scenario；
- report format。

### NFR-003 可测试性

核心模块应有单元测试。

### NFR-004 可读性

代码结构清晰，函数命名明确，关键逻辑有注释。

### NFR-005 安全性

项目不得包含真实密钥、真实隐私数据或真实攻击目标。

### NFR-006 可展示性

项目应适合 GitHub 展示，包含截图、架构图、运行示例和 Demo 报告。

## 12. 验收标准

第一阶段验收标准：

1. 可以通过 CLI 成功运行一次评测；
2. 可以加载 YAML 测试用例；
3. 可以评测 vulnerable 和 safe 两种 target；
4. 可以生成 JSON 报告；
5. 可以生成 Markdown 报告；
6. 至少有 8 条测试用例；
7. 至少有 10 个 pytest 测试；
8. README 中包含安装和运行方法。

第二阶段验收标准：

1. FastAPI 后端可运行；
2. React 前端可访问；
3. 可以从页面发起评测；
4. 可以查看历史评测；
5. 可以查看风险分布和失败详情。

第三阶段验收标准：

1. docker compose up 可以启动完整系统；
2. GitHub Actions 可以通过；
3. README 完整；
4. docs 文档完整；
5. 项目适合公开上传 GitHub。

## 13. Roadmap

### v0.1 MVP

- CLI 评测；
- YAML scenario；
- MockProvider；
- VulnerableDemoApp；
- SafeDemoApp；
- JSON / Markdown 报告。

### v0.2 Backend

- FastAPI；
- SQLite；
- REST API；
- 历史评测管理。

### v0.3 Frontend

- React Dashboard；
- 结果可视化；
- 报告查看。

### v0.4 Provider 扩展

- Ollama；
- OpenAI-compatible API；
- 本地模型。

### v0.5 RAG 安全扩展

- 文档权限标签；
- RAG 越权测试；
- 检索结果审计。

### v1.0 开源稳定版

- Docker Compose；
- CI；
- 完整文档；
- 示例报告；
- 架构图；
- Demo 视频。