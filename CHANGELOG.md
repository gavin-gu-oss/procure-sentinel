# Changelog

All notable changes to `ProcureSentinel` are documented in this file.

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
