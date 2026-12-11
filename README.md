# ProcureSentinel — 跨境间接采购供应商资格审查开源引擎

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/)

**ProcureSentinel** 是一款专为**跨境企业与金融科技间接采购（Indirect Procurement）**设计的模块化供应商资格审查开源引擎。它融合了批量工商征信初筛、国际制裁排查、围标与关联交易图谱碰撞、短名单资料包零幻觉全文审阅、以及公网舆情补全五大核心能力。

---

## 核心痛点与设计理念

传统采购资格审查存在三大割裂：
1. **单靠国内征信（企查查/天眼查）**：查不到新加坡/欧美海外主体与 OFAC/EU/UN 国际制裁名单。
2. **单靠公网搜索研报**：穿透不了中国内地工商股权、参保人数与同批次围标关联。
3. **单靠通用 RAG 审阅标书与 DPA**：向量切片极易丢失“责任上限除外条款”等关键限定词并产生幻觉。

**ProcureSentinel 采用“漏斗分层 + 境内/境外双区路由 + 本地隐私隔离”架构：**

```text
报名供应商 CSV ──► [1. 管辖区双区路由] ──► CN: 企查查/天眼查 MCP (断点续爬)
                                      ├──► SG: ACRA Open Data (免费初筛) + EIQ API
                                      └──► Global: OpenSanctions / Yente 制裁与 PEP 筛查
                          │
                          ▼
               [2. 红线一票否决引擎] ──► 自动剔除制裁、失信、空壳、吊销主体（节省 60%+ 后续成本）
                          │
                          ▼
            [3. 内存围标与关联交易图谱] ──► 同批次共用实控人/高管/地址/电话碰撞 + 本地内部回避名单离线比对
                          │
                          ▼ (仅 3-5 家 Shortlist 短名单进入深度审查)
         [4. 五专家 Agent 全文零幻觉审包] ──► 法务/财务/信息安全/技术交付/合规ESG 直读原文 + 确定性引号页码复核
                          │
                          ▼
         [5. 公网舆情补全 + 审批包编译] ──► 交互式 HTML 看板 + 多 Sheet Excel 矩阵 + 带溯源 Markdown 审批档案
```

---

## 快速开始（30 秒离线体验完整闭环）

内置 `mock` 演示模式，无需配置任何付费 API Key 即可体验全部五步漏斗（包含中国/新加坡/欧美主体路由、围标抓捕、内部利益冲突预警、DPA/SOC2 全文零幻觉核验以及 HTML/Excel/Markdown 三件套输出）：

```bash
# 1. 安装（推荐 Python 3.10+）
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"

# 2. 运行端到端完整演示（自动生成 outputs/demo/ 下三份报告）
procure-sentinel demo --output-dir outputs/demo

# 3. 查看生成的交互式看板与 Excel 矩阵
open outputs/demo/dashboard.html          # macOS
open outputs/demo/screening_matrix.xlsx   # macOS
```

---

## 生产环境接入指南（Live Mode）

1. 复制环境变量模板并填写真实凭证（`.env` 已被 `.gitignore` 严格忽略）：
   ```bash
   cp .env.example .env
   ```
2. 分别配置需要启用的数据源：
   * **中国内地（企查查 MCP）**：填写 `QCC_MCP_TOKEN`。**避坑提示**：企查查官方接口拦截境外代理 IP（报错 `100002`），在 Clash / 代理规则中请务必将 `*.qcc.com` 设为 `DIRECT` 直连。
   * **中国内地（天眼查 MCP 备选）**：填写 `TYC_MCP_TOKEN`。
   * **新加坡（ACRA）**：初筛默认走 Data.gov.sg 免费开放数据接口（验证 UEN、状态、地址与 SSIC）；短名单深度股权可接入 ACRA API Marketplace EIQ 或直接将供应商提供的 BizFile+ PDF 放入 `dataroom/` 交由本地审阅引擎提取。
   * **国际制裁（OpenSanctions / Yente）**：填写 `OPENSANCTIONS_API_KEY` 或指向自建 Yente 容器。
   * **短名单五专家审包与公网舆情**：配置任意 OpenAI 兼容 LLM 端点（`LLM_API_BASE` / `LLM_API_KEY` / `LLM_MODEL`）与可选 `TAVILY_API_KEY`。

3. 执行真实批次审查：
   ```bash
   procure-sentinel screen \
     --input my_rfp_vendors.csv \
     --profile profiles/it_cloud_ai.yaml \
     --watchlist private_config/internal_watchlist.csv \
     --output-dir outputs/rfp_2026_q4 \
     --mode live
   ```

4. 作为标准 MCP Server 挂载到 Claude Desktop / Cursor / Gemini CLI：
   ```bash
   procure-sentinel mcp-server
   ```

---

## 合规与开源许可声明（重要）

1. **企业隐私物理隔离**：开源引擎与企业私有配置彻底解耦。请将真实内部回避名单、供应商保密标书与自定义阈值放入 `private_config/`、`datarooms/` 或 `outputs/`，上述路径已在 `.gitignore` 中默认拦截，严禁提交至公有仓库。
2. **第三方数据授权提示**：
   * 本项目代码遵循 **MIT License**。
   * 若接入 **OpenSanctions** 聚合数据集，请注意其默认数据许可为 `CC BY-NC 4.0`（非商业用途）；用于企业生产商用环境时，请购买 OpenSanctions 商业数据授权，或切换为直连官方免费制裁清单（OFAC SDN / EU / UN XML）。
   * 企查查 / 天眼查 MCP 需使用合法企业授权 Token 并遵守各自平台数据使用条款。

---

## 目录结构

* `docs/PRD.md` — 完整产品需求文档与间采资审漏斗设计
* `docs/ARCHITECTURE.md` — 系统架构、双区路由与零幻觉页码校验机制说明
* `profiles/` — 脱敏 YAML 品类审查规则模板（IT 云与 AI、车载硬件与 IoT、市场会展、外包客服与催收、车辆与资产服务、企业综合运营，共 6 套）
* `docs/GLOBAL_GOVERNANCE_PLAYBOOK.md` — 去公司化的降本确权、跨境财税 TCO、上市级内控与联审口径
* `procure_sentinel/core/` — 双区路由器、内存围标/关联交易图谱引擎、红线与 10 分制评分引擎
* `procure_sentinel/connectors/` — 企查查 MCP、天眼查 MCP、新加坡 ACRA、OpenSanctions 适配器与 JSONL 断点续传管理器
* `procure_sentinel/reviewers/` — 五大采购专家 Agent 提示词、确定性引号/页码校验器、本地资料包审阅器与双语 OSINT 检索器
* `procure_sentinel/reports/` — 交互式 HTML 风险看板、多 Sheet 样式化 Excel 导出器、审批留痕 Markdown 编译器
* `procure_sentinel/mcp_server/` — 标准 stdio JSON-RPC 2.0 MCP Server
* `skill/SKILL.md` — Agent Skill 清单文件
* `scripts/push_to_github.sh` — 含隐私自检与自动单测的一键推送 GitHub 脚本
