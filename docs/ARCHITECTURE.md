# ProcureSentinel 技术架构设计 (v0.1)

## 1. 分层解耦架构

1. **Connector Layer (`procure_sentinel/connectors/`)**
   - 统一抽象 `BaseConnector`，内置 `CheckpointStore`（JSONL 增量落盘，中断重启自动跳过已拉取供应商，复用 `qcc-mcp-batch` 断点续爬思想）。
   - `QCCMCPConnector`：封装企查查官方 MCP JSON-RPC 调用，内置代理环境变量检测，防范境外 IP 触发 `100002` 报错。
   - `TYCMCPConnector`：天眼查 MCP 备选适配器。
   - `SGACRAConnector`：双层设计——初筛层调用 Data.gov.sg CKAN DataStore API（免费，验证 UEN/状态/SSIC/地址）；深度层预留 ACRA EIQ API 与本地 BizFile+ PDF 协同接口。
   - `OpenSanctionsConnector`：对接 OpenSanctions API 或自建 Yente 容器，覆盖 OFAC/EU/UN/PEP 清单。

2. **Deterministic Core Layer (`procure_sentinel/core/`)**
   - `JurisdictionRouter`：基于正则与国家提示词识别 CN（18 位统一社会信用代码或中文企业名）、SG（9–10 位 UEN 或 Pte. Ltd.）与 Global 主体。
   - `CollusionGraphEngine`：纯内存无外部依赖的关系图谱引擎。检测两类高危风险：
     1. **横向围标（Peer-to-Peer Collusion）**：同批次两家及以上投标人共享实控人、法定代表人/董事、提交电话、邮箱域名或标准化注册/办公地址。
     2. **纵向利益冲突（Internal COI / Related Party）**：投标人名称、信用代码、实控人或高管命中企业本地 `internal_watchlist.csv`。
   - `ScoringEngine`：YAML 声明式红线一票否决引擎 + 10 分制加权计算引擎（强制校验权重之和等于 1.00，输出保留 1 位小数）。

3. **Shortlist Zero-Hallucination Review Layer (`procure_sentinel/reviewers/`)**
   - 借鉴全文直读思想，摒弃传统固定分块向量检索（RAG），按页提取原始文本（保留 `[PAGE N]` 锚点）。
   - 调度 5 个间采专家 Agent（`Legal & DPA`、`Financial`、`InfoSec & Privacy`、`Tech & Delivery`、`Compliance & ESG`）生成结构化风险条目（含 `source_file`、`page_number`、`exact_quote`）。
   - **`QuoteVerifier` 确定性核验门禁**：将模型输出的 `exact_quote` 与对应文件第 `page_number` 页原文做精确匹配与空白/标点归一化匹配，支持跨邻页自动纠偏，返回 `VERIFIED` / `VERIFIED_ADJACENT_PAGE` / `UNVERIFIED` 状态。

4. **Reporting & MCP Output Layer (`procure_sentinel/reports/`, `mcp_server/`)**
   - **HTML Dashboard**：单文件离线可交互看板，支持按风险等级/管辖区筛选，低饱和灰蓝护眼配色，展开即可查看带页码溯源的原文引号。
   - **Excel Matrix**：`openpyxl` 生成 4 个格式化工作表（总览与柱状图、全量初筛明细、围标与 COI 预警表、短名单资料审阅台账），内置条件格式与自动列宽。
   - **MCP Server**：标准 stdio JSON-RPC 2.0 服务，可直接被支持 MCP 的 AI 客户端挂载调用。
