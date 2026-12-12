# ProcureSentinel — 跨境间接采购供应商资格审查开源引擎

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/)

中文 | [English](README.en.md)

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

## 采购方法库与多平台导入包（v1.3.0 新增）

资审引擎之外，`skills/` 提供一套可直接导入 AI 助手的跨境间接采购方法库，五份文件（v1.4.0 加支出管理扩展），节号 §0–§29 全局统一；v1.5.0 起增至八份，加行业包、地区监管包、实操手册，节号扩到 §0–§51：

| 文件 | 管什么 |
| :--- | :--- |
| `skills/indirect-procurement-core.md` | 公司画像（用前先填）、公开规则与通行做法对标、采购制度与 DOA、技能地图、支出分析与降本确权、管理层汇报与 KPI |
| `skills/procurement-sourcing-methods.md` | 需求到付款 12 步、招标/询比价/竞价/竞争性谈判/直接委托的适用条件与档位、境内招投标法定程序、内控、评标与合同红线 |
| `skills/procurement-vendor-cost.md` | 七类供应商资审、分级与外包合同条款、跨境税务 TCO、云与大模型成本、回收率付费、英文谈判 |
| `skills/procurement-toolkit.md` | 台账模板字段、周报与邮件、招标文件包与审核清单、泰国与日本属地要点、系统选型、新任负责人 90 天计划 |
| `skills/procurement-spend-management.md` | 支出管理扩展：费用管理与成本管理两条线、单位成本口径、采购降本职责边界、第三方风险四框架（BCBS d605、SR 23-4、141 号文、DORA）与七步生命周期、组织成熟度五级六维与 20 道自查题 |
| `skills/procurement-industry-packs.md`（v1.5.0） | 行业中立化与通用品类路由；金融、互联网与 SaaS、AI、机器人与先进制造、新能源、零售与消费品六个行业包（典型品类、降本杠杆、主要风险）；公司规模三档（初创、中型、大型的授权档、制度深度、人手配置） |
| `skills/procurement-regional-packs.md`（v1.5.0） | 中国内地、新加坡、欧盟、美国、日本、泰国、马来西亚七地监管包：第三方与外包风险、数据保护与跨境、采购程序与反贿赂和竞争法、电子发票与预提税，每行带官方来源、日期和核实状态，附合同条款落点 |
| `skills/procurement-playbooks.md`（v1.5.0） | 费控规则包（动因预算、滚动预测、Showback/Chargeback、费用政策、自动化规则）、应该成本模型、SRM 与 QBR 和联合降本、谈判 BATNA 与让步计划和复盘库、Rate Card 与 SOW 里程碑、引导式采购、影子 AI 自查、立项三问、CUD、动态贴现 |

* **用前先填公司画像**：按 core §1 的九项（v1.5.0 起加行业、规模档、经营地区三项，共十二项）在本地写 `private_config/company-profile.md`（已被 `.gitignore` 拦截），再提供给助理。手册里的审批档位均为示例，待替换为本公司 DOA。
* **三平台导入包**：`skills/platforms/` 下有 Claude 技能、ChatGPT 自定义 GPT、Gemini 技能与 Gem 的导入文件，由 `python3 scripts/build_platforms.py --zip outputs/skill-zips` 生成，导入步骤见各平台的 `导入步骤.md`。
* **台账模板**：`templates/` 11 张 CSV（需求单、采购策略、例外单、支出透视、机会管道、降本确权、续约台账、关联交易上限、供应商长名单、绩效评分、回避名单），示例行均为虚构。v1.5.0 新增 6 张：应该成本、费率卡、SOW 里程碑、季度业务回顾、谈判复盘、费用回挂，共 17 张。
* **选行业包、规模档和地区包（v1.5.0）**：先按 industry §30.5 选行业包、§37 定规模档，再按 regional §38.1 判断要读哪几地；原以金融服务公司为例的内容（车辆与资产服务、催收、按回收率付费）归入金融行业包，原文保留。
* **应该成本测算（v1.5.0）**：`python3 scripts/should_cost.py examples/sample_should_cost.csv`，按材料、工时、管理费、利润自下而上算应该成本，输出报价偏离率和白痴指数，超过阈值（默认 30%，示意）的标出复核。
* **成熟度自测（v1.5.0）**：`python3 scripts/maturity_check.py examples/sample_maturity_answers.json`，按 spend §21.1 的五级六维和 20 道题输出总级、明年目标、先补的维度和先做的题。
* **回收率付费测算**：`python3 scripts/recovery_model.py examples/sample_recovery_scenario.json`，比较固定费、低固定加超额佣金、纯佣金三种收车与处置服务费方案的净回收和盈亏平衡回收率。
* **去公司化扫描**：`tests/test_no_company_info.py` 每次测试都检查邮箱只用示例地址、私有目录没被提交；在本地 `private_config/sensitive_terms.txt`（已被 `.gitignore` 拦截）写好自己的敏感词表后，还会扫描全仓库文本和文件路径，命中即失败。词表本身不进仓库。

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
* `skills/` — 八份采购方法手册（v1.5.0 起）与 `skills/platforms/` 三平台导入包
* `templates/` — 17 张 CSV 台账模板（虚构示例行；v1.5.0 新增 6 张）
* `scripts/build_platforms.py`、`scripts/recovery_model.py` — 导入包生成与回收率付费测算
* `scripts/should_cost.py`、`scripts/maturity_check.py` — 应该成本测算与组织成熟度自测（v1.5.0）
* `CONTRIBUTING.md` — 贡献指南：只加不删、来源与日期、示意数字标注、去公司化扫描（v1.5.0）
* `scripts/push_to_github.sh` — 含隐私自检与自动单测的一键推送 GitHub 脚本
