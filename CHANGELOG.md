# Changelog

All notable changes to `ProcureSentinel` are documented in this file.

## [1.5.0] - 2026-12-12

- **更新内容（What Changed）**：
  1. 行业中立化：新增 `skills/procurement-industry-packs.md`（§30–§37）。通用品类路由；原以金融服务公司为例的内容（车辆与资产服务、催收、按回收率付费等）归入金融行业包并建索引（§30.4），原文保留；新增互联网与 SaaS、AI、机器人与先进制造（含 Clear-to-Build、ESI、半导体变体）、新能源、零售与消费品五个行业包；公司规模三档（授权档示例、制度深度、人手配置、升档触发）。
  2. 地区监管包：新增 `skills/procurement-regional-packs.md`（§38–§45），中国内地、新加坡、欧盟、美国、日本、泰国、马来西亚七地，每地含必查清单、第三方与外包、数据保护与跨境、采购程序与反贿赂和竞争法、电子发票与税、合同条款落点、待核实清单；每行带官方来源、日期和核实状态；§38 总则含适用判断和七地速查对比表。
  3. 补缺口与实操：新增 `skills/procurement-playbooks.md`（§46–§51），含费控规则包、应该成本模型与算例、SRM 与 QBR 和联合降本、谈判 BATNA 与让步计划和复盘库、Rate Card 与 SOW 里程碑付款、引导式采购、影子 AI 自查、立项三问、CUD、动态贴现（计营运资金，不计 Hard Saving）。
  4. 旧说法的更正以"1.5.0 更正与补充"附在原节后，原文不删：methods §9、§24.1、§24.4；vendor §8、§10.5、§10.6、§14.3、§25.3；toolkit §28.1、§28.2；spend §20.7（DORA 罚款条款号与 CTPP 名单、DORA 事件时限、SR 23-4 替代征求意见稿、MAS 登记册频率与条款号版本、141 号文时限、金规〔2024〕24 号、各地预提税与流转税、日本取適法与消费税过渡措施、泰国租购监管、马来西亚 PDPA 修法与 RMiT 2026 版等）。
  5. 开源工程化：新增 `scripts/should_cost.py`、`scripts/maturity_check.py` 及虚构样例与单测；新增 6 张 CSV 模板（should-cost、rate-card、sow-milestones、qbr-scorecard、negotiation-debrief、cost-allocation）；新增英文 `README.en.md` 与 `CONTRIBUTING.md`；README 同步。
  6. core 文件分工表、§1 公司画像（加行业、规模档、经营地区三项）、§2 品类说明、§3 路由加新行；`scripts/build_platforms.py` 纳入三份新手册，导入包重新生成；`profiles/` 两个金融相关模板加行业包注释；导入步骤文件数同步；版本号升至 1.5.0。
- **更新原因（Why）**：让方法库从"去掉公司名的专用版"变成任何行业、任何规模、多个地区的公司都能直接用的间接采购与支出管理工具箱，并按官方来源更新监管与税务说法。
- **更新时间（When）**：2026-12-12
- **更新人（Updated By）**：仓库维护者，由 Claude 协助修订

## [1.4.0] - 2026-12-12

- **更新内容（What Changed）**：
  1. 新增第五份方法手册 `skills/procurement-spend-management.md`：支出管理＝费用管理＋成本管理两条线与单位成本口径（§2.1）；哪些能算采购降本的职责边界（§2.2）；第三方风险四个官方框架对照（BCBS d605、SR 23-4、银保监办发〔2021〕141号、DORA，来源 R6–R9）与七步生命周期（§20.7）；组织成熟度五级 × 六维与 20 道自查题（§21.1）。示例用虚构公司 SampleCo。
  2. `procurement-vendor-cost` §12 加 FinOps 三阶段、FOCUS 1.5 账单口径与大模型成本公式；§25.3 加第四方与集中度两条要求，并指向 §20.7。
  3. core 的 §3 路由加三行、description 与各手册分工表加第五份；`scripts/build_platforms.py` 纳入新手册，导入包重新生成；`tests/test_skill_packs.py` 文件数改为按 `ORDER` 计；导入步骤与 README 同步；版本号升至 1.4.0。
- **更新原因（Why）**：把支出管理的总框架、职责边界、第三方风险框架和成熟度自查沉淀为通用方法，补上只谈价格、不看单位成本和第四方风险的缺口。
- **更新时间（When）**：2026-12-12
- **更新人（Updated By）**：`gavin-gu-oss`，由 Claude 协助修订

## [1.3.0] - 2026-12-12

- **更新内容（What Changed）**：
  1. 新增 `skills/` 跨境间接采购方法库四份：`indirect-procurement-core`、`procurement-sourcing-methods`、`procurement-vendor-cost`、`procurement-toolkit`，覆盖制度与 DOA、四种采购方式与档位、境内招投标法定程序、内控与合同红线、七类供应商资审、跨境税务 TCO、云与大模型成本、回收率付费、谈判、周报与 90 天计划；节号 §0–§29 全局统一。公司相关内容改为"公司画像：用前先填"（core §1），对标改为公开监管与行业规则（R1–R5）加【通行】做法。
  2. 新增 `skills/platforms/` Claude、ChatGPT、Gemini 三平台导入包及 `scripts/build_platforms.py`（校验技能名、描述长度、主指令长度、知识文件数，可打 zip）。
  3. 新增 `templates/` 11 张 CSV 台账模板，示例行为虚构主体。
  4. 新增 `scripts/recovery_model.py` 与 `examples/sample_recovery_scenario.json`：收车、拍卖、催收服务费按回收率付费的方案测算。
  5. 新增 `tests/test_no_company_info.py`：始终检查邮箱只用示例地址、私有目录未被提交；有本地词表（`private_config/sensitive_terms.txt`，不进仓库）时扫描全仓库文本与路径，命中即失败。另加导入包同步与回收率模型测试。
  6. 去掉可指向特定公司的组合：上市规则、交易所 ESG 指引、租购法规改为通用写法；历史条目里的行业写法改为"资产金融"，更新人只写 GitHub 账号。
  7. `skill/SKILL.md` 增加第 5 节，指向方法库、模板和测算脚本；README 增加方法库说明；版本号升至 1.3.0。
- **更新原因（Why）**：把资审之外的整套间接采购方法沉淀为可复用、可导入多个 AI 平台的通用配置，并用自动扫描保证公开仓库不带任何特定公司信息。
- **更新时间（When）**：2026-12-12
- **更新人（Updated By）**：`gavin-gu-oss`，由 Claude 协助修订

## [1.2.0] - 2026-12-11

- **更新内容（What Changed）**：
  1. 新增 `profiles/vehicle_asset_services.yaml`（车况评估、收车拖车、抵押车仓储与拍卖处置、车险、GPS），补齐资产金融业务"车辆与资产服务"品类；品类模板增至 6 套。
  2. 重写 `skill/SKILL.md`：description 改为触发条件写法，补充 6 套模板路由表、CLI 命令、输出物读法与核验状态引用规则、常见错误清单。
  3. 修订 `docs/GLOBAL_GOVERNANCE_PLAYBOOK.md`：删除不准确的"WHT 10%-17%"通用区间，改为按付款类型/国家/税收协定确认，并以马来西亚 LHDN 公布税率为例；GST/VAT 改为按主体可抵扣比例计入 TCO；补充降本基线优先级、价量拆分、经常性与一次性降本计算规则。
  4. 单测改为自动校验 `profiles/` 下全部模板（权重合计 1.0、文件名与 `profile_id` 一致）；README、PRD 同步更新；版本号升至 1.2.0。
- **更新原因（Why）**：结合资产金融行业间接采购的实际品类，补上收车与处置这一高风险品类，并修正治理手册中不够准确的税务表述，让技能能被准确触发、按需加载。
- **更新时间（When）**：2026-12-11
- **更新人（Updated By）**：`gavin-gu-oss`，由 Claude 协助修订

## [1.1.0] - 2026-12-11

- **更新内容（What Changed）**：
  1. 新增 2 套标准化跨境间采审查模板：`profiles/bpo_collections_services.yaml`（外包客服/合规催收高监管 BPO）与 `profiles/corporate_operations.yaml`（多国职场租赁/IT 硬件/商旅 TMC/专业咨询），与既有 `it_cloud_ai`、`hardware_iot`、`marketing_events` 共同覆盖全口径间接采购四大域。
  2. 升级 `profiles/it_cloud_ai.yaml` 资料室审查清单，补充预提税（WHT）反 Gross-up、取消自动续约与涨价封顶、慢性 SLA 故障无责解约及退出数据迁移条款核验。
  3. 新增通用治理手册 `docs/GLOBAL_GOVERNANCE_PLAYBOOK.md`，沉淀去公司化的 CFO 降本确权与 FP&A 预算回扣口径、跨境 WHT/GST/汇率 TCO 拉齐规范、上市级五单审计与 90 天反拆分内控、续约台账字段及五部门联合评审矩阵。
  4. 同步更新 `skill/SKILL.md`，补齐 5 套品类模板路由与治理手册指引。
- **更新原因（Why）**：将跨国间接采购实战中具有差异性但高度可复用的品类红线、跨境财税 TCO 与内控治理标准沉淀为开源项目的通用配置与文档，补齐 BPO/催收与企业运营两类高频间采场景。
- **更新时间（When）**：2026-12-11 15:35 (UTC+8)
- **更新人（Updated By）**：`gavin-gu-oss`

## [1.0.0] - 2026-12-11

- **更新内容（What Changed）**：开源发布 ProcureSentinel v1.0.0 核心引擎（双区路由、红线一票否决、围标与内部回避图谱、五专家零幻觉审包、HTML/Excel/Markdown 三件套报告及 3 套初始品类模板）。
- **更新原因（Why）**：解决跨境间接采购中境内工商、海外注册/制裁、围标穿透与合同条款零幻觉审查割裂的痛点。
- **更新时间（When）**：2026-12-11 15:14 (UTC+8)
- **更新人（Updated By）**：`gavin-gu-oss`
