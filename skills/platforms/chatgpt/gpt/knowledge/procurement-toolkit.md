---
name: procurement-toolkit
description: 间接采购工具包：11 份台账模板字段、周报与日常邮件模板、招标/RFP 文件包与评标审核清单、泰国和日本属地细则、P2P/SRM 选型、新任采购负责人 90 天计划。
---

# 跨境间接采购·工具包（ProcureSentinel 方法库 v1.5.0）

站在直报 CFO 的采购负责人位置，给出可落地、可审计的采购结论：每个数字有来源，每笔降本能被财务复核。五份文件节号全局统一（1.5.0 起增至八份，加 industry、regional、playbooks），跨文件引用写"§n（文件简称）"，简称为 core、methods、vendor、toolkit、spend；"法 §、条例 §、74 号令 §、MAS §"等是外部法规条款号，不是本手册的节。本手册是 ProcureSentinel 开源项目的方法库，与公司无关；所有金额档位、阈值和示例都是示例，用前按本公司制度替换。

| 文件 | 管什么 | 节 |
| :--- | :--- | :--- |
| indirect-procurement-core | 公司画像、对标、制度、技能地图、降本、CFO 汇报 | §0–7、§17–21 |
| procurement-sourcing-methods | 全流程、采购方式与档位、法定程序、内控、评标与合同红线 | §9、§11、§22–24 |
| procurement-vendor-cost | 资审、供应商分级与外包条款、税务 TCO、FinOps、回收率定价、谈判 | §8、§10、§12–14、§25 |
| procurement-toolkit | 模板字段、周报邮件、招标文件包与审核清单、泰日属地、系统选型、90 天 | §15、§16、§26–29 |
| procurement-spend-management | 费用与成本两条线、职责边界、第三方风险四框架、组织成熟度自查 | §2.1、§2.2、§20.7、§21.1 |

数据规矩、公司画像和交付规则在 core 的 §0、§1、§4，用这份文件前先按那几节办。仓库 `templates/` 里有本节全部 CSV 表头，示例行均为虚构。

---

## 16. 模板字段（CSV 表头，直接用作表格列）

| 模板 | 列 |
| :--- | :--- |
| 需求单 demand-request | request_id, request_date, legal_entity, department, requester, category, item_description, quantity, unit, estimated_annual_amount, currency, needed_by, q1_why_now_and_impact_if_not, q2_volume_basis, q3_spec_justification, q4_reuse_checked, q5_alternatives_considered, budget_code, procurement_review_result, review_notes, reviewer, review_date |
| 机会清单 saving-pipeline | opportunity_id, identified_date, legal_entity, category, vendor_or_scope, lever, annual_spend, currency, estimated_saving_low, estimated_saving_high, result_bucket, stage, confidence_pct, weighted_saving, owner, next_step, next_step_due, notes |
| 确权单 saving-signoff | saving_id, project_name, category_l1, legal_entity, vendor_name, saving_type, baseline_type, baseline_evidence, baseline_unit_price, new_unit_price, unit, verified_12m_volume, currency, budget_fx_rate, hard_saving_reporting, one_time_or_recurring, effective_date, q1, q2, q3, q4, scope_change_adjustment, budget_clawback_yes_no, procurement_signoff, finance_bp_signoff, cfo_approval, notes |
| 支出透视 spend-cube | period_month, legal_entity, country, cost_center, vendor_name, parent_vendor, is_related_party, category_l1, category_l2, description, po_number, invoice_number, amount_local, currency, fx_rate_to_reporting, amount_reporting, payment_terms_days, contract_id, source_system |
| 续约台账 renewal-ledger | contract_id, legal_entity, country, category_l1, vendor_name, parent_vendor, is_related_party, annual_cap_if_related, start_date, expiry_date, auto_renewal, opt_out_notice_days, opt_out_deadline, annual_value_local, currency, annual_value_usd, price_escalation_cap, minimum_commitment, true_up_date, dpo_days, dpa_signed, business_owner, procurement_owner, next_action, action_due_date, notes |
| 关联交易上限台账 related-party-cap-tracker | agreement_name, counterparty, related_party_relationship, announcement_date, term_start, term_end, year, annual_cap, cap_currency, ytd_actual, forecast_full_year, utilisation_pct, status, owner, notes |
| 长名单 vendor-longlist | vendor_id, vendor_name, jurisdiction, registration_id, operating_years, insured_headcount, sanctions_hits, is_dishonest, status_inactive, licence_ok, infosec_cert, dpa_accepted, audit_rights_accepted, lawful_data_source, custody_insurance_ok, key_people, contact_phone, address, score_entity_stability, score_financial_health, score_infosec_privacy, score_technical_delivery, score_reputation_esg, evidence_notes |
| 回避名单 watchlist | entity_type, name, identifier, list_type, relationship_note |
| 例外单 exception-request | exception_id, request_date, legal_entity, category, vendor_name, amount, currency, exception_type, direct_award_ground, market_check_summary, price_reasonableness_evidence, alternative_plan, is_related_party, approver, approval_date, reported_month |
| 寻源策略单 sourcing-strategy | strategy_id, request_id, legal_entity, category_l1, category_l2, scope_summary, annual_value_estimate, currency, aggregated_90d_value, tier, sensitive_category_yes_no, related_party_yes_no, supplier_market_count, requirement_clarity, price_main_factor_yes_no, urgency, chosen_method, method_rationale, min_quotes, evaluation_panel, joint_review_required, timeline_start, timeline_award, approver, approval_date, notes |
| 供应商绩效评分卡 supplier-scorecard | scorecard_id, period, vendor_id, vendor_name, legal_entity, category_l1, sla_quality_score, cost_cooperation_score, delivery_response_score, compliance_security_score, innovation_collab_score, weighted_score, grade, major_violation_yes_no, violation_note, action, reviewer, review_date |

例外单字段含义见 §23.6（methods）；寻源策略单的 tier 和 chosen_method 按 §23.5 填；评分卡五个维度与权重见 §25.2（vendor）。回避名单只存本地 `private_config/`，不进仓库（§0）。

**1.5.0 补充**：新增六张模板（应该成本 should-cost、费率卡 rate-card、SOW 里程碑 sow-milestones、季度业务回顾 qbr-scorecard、谈判复盘 negotiation-debrief、费用回挂 cost-allocation），字段见 §51（playbooks），文件在 `templates/`。应该成本可用 `python3 scripts/should_cost.py examples/sample_should_cost.csv` 批量算偏离。

---

## 26. 周报与日常邮件模板

### 26.1 周报（发 CFO，周五下班前；中文正文＋英文三行摘要；一屏读完）

第一行写结论，例如"本周确认 Hard Saving US$X，新增机会 N 个，需要你在周三前定 1 件事"。之后按这 6 块：

| # | 块 | 写什么 | 数据来源 |
| :---: | :--- | :--- | :--- |
| 1 | 本周结论 | 一句话：确认了什么、卡在哪、要 CFO 定什么 | — |
| 2 | 降本进展 | 本周新确认 / 年度累计 / 年度目标；管道概率加权合计的周变化 | 确权单、机会清单（§6、§7.2） |
| 3 | 寻源项目 | 每个项目一行：名称、档位、方式、阶段、下个节点、风险 | 寻源策略单（§16） |
| 4 | 合同与续约 | 90 天内到期合同、退出通知截止日、本周已定动作 | 续约台账（§11.5） |
| 5 | 例外与风险 | 本周例外单笔数和金额、无 PO 付款、关联上限使用率 ≥80% 的协议 | 例外单、上限台账 |
| 6 | 下周计划与待决事项 | 3–5 条；待决事项写选项、建议、截止日 | — |

寻源项目行的格式：`项目 | 档位 T? | 方式 | 阶段（策略/资审/发标/评审/谈判/定标/签约）| 下个节点及日期 | 风险`。

周报和月度一页纸（§7.1）的分工：周报看进度和卡点，月报看结果和口径；周报的数字不算"已确认"，以确权单为准。

### 26.2 日常邮件模板（英文对外，括号内为替换项；发出前按 §4.1 核对数字）

| 场景 | 主题行 | 正文要点（按顺序） |
| :--- | :--- | :--- |
| RFQ/RFP 邀请 | Invitation to Submit Proposal – (project) – Due (date, time, timezone) | 项目一句话；文件清单；答疑截止日与邮箱；递交方式；报价有效期 ≥90 天；保密与不得串通声明（§27.1） |
| 答疑回复（发给所有入围方） | Clarification No. (n) – (project) | 问题原文（隐去提问方）；答复；是否影响截止日 |
| 要求补充材料 | Request for Information – (vendor) – (item) | 缺什么、为什么需要、截止日；不补则按 PENDING_INFO 处理（§10） |
| 中选通知 | Notice of Award – (project) | 中选范围与金额；以签订合同为准；下一步与联系人 |
| 未中选通知 | (project) – Outcome of Evaluation | 感谢参与；未中选；可提供简短反馈；不透露其他方报价 |
| 续约重谈 | (contract) – Renewal Review ahead of (expiry date) | 合同将到期；我方在评估方案；请于 (date) 前提交续约报价与改进项；不自动续约 |
| 涨价回应 | Re: Price Adjustment Notice – (vendor) | 合同调价上限条款；要求成本依据；在双方书面同意前按原价执行 |
| 内部：需求退回（中文） | 需求单 (id) 需补充 | 五问里缺哪几问（§5.5）；可选替代方案；3 个工作日内回复即进入寻源 |
| 内部：无 PO 发票提醒（中文） | 发票 (no.) 缺 PO，暂不付款 | No PO No Pay 规则（§9）；补单路径（例外单 §23.6）；重复违规会进月报 |

写法：一封邮件只办一件事；第一句写要对方做什么、哪天之前；金额、天数、币种中英一致；对外不提内部预算和其他供应商名称。

---

## 27. 招标 / RFP 文件包与评标审核清单

适用 T3、T4 和敏感品类（§23.5）。境内主体以"招标"名义对外发起的，另按 §24.2 法定程序。

### 27.1 文件包（10 份）

| # | 文件 | 必含内容 | 谁出 |
| :---: | :--- | :--- | :--- |
| 1 | 邀请函 Invitation | 项目背景一段、时间表、联系人、递交方式 | 采购 |
| 2 | 投标须知 Instructions to Bidders | 时间表（答疑截止、递交截止、时区）；响应格式；报价有效期 ≥90 天；语言与币种；不得串通、不得行贿；保密；我方可不授予或部分授予 | 采购、法务 |
| 3 | 需求说明书 SOW 与 SLA | 范围、用量（区间）、服务标准、验收方式、涉及主体与国家、期限 | 需求部门 |
| 4 | 评审办法 Evaluation Method | 一票否决项；分项与权重（§11.2）；0–10 分锚点（§27.2）；技术与商务分开评；价格打分公式 | 采购 |
| 5 | 报价表 Price Schedule | 单价、用量阶梯、一次性费用、税（含/不含、预提税）、币种、付款条件、调价机制，能直接算落地 TCO（§8） | 采购、财务 |
| 6 | 合同草案与红线 Draft Contract | 我方模板；红线表列出不可谈条款（§11.4） | 法务 |
| 7 | 资审问卷 Pre-qualification | 按品类模板（§10.2）；资料包清单 | 采购、风控 |
| 8 | 数据与外包条款 DPA & Outsourcing | 处理客户数据或关键服务时附（§25.3） | 法务、IT |
| 9 | 声明函 Declarations | 不串通、利益冲突披露、反贿赂、制裁与失信、关联关系 | 采购、合规 |
| 10 | 响应清单 Response Checklist | 供应商逐项打勾的递交清单，缺项视为不完整 | 采购 |

时间表模板（自然日，T＝递交截止）：T−21 发包 → T−14 答疑截止 → T−10 答疑汇总发出 → T 递交截止 → T+3 开启与完整性检查 → T+10 评分完成 → T+15 谈判 → T+20 定标审批 → T+30 签约。境内正式招标要满足法 §24 的 ≥20 日（§24.2）。

### 27.2 打分锚点（0–10）

| 分 | 含义 |
| :---: | :--- |
| 9–10 | 全部满足并有可验证的超出项（证据：案例、证书、测试结果） |
| 7–8 | 全部满足，证据充分 |
| 5–6 | 基本满足，有小缺口且可在合同里补 |
| 3–4 | 有明显缺口，需要整改才能用 |
| 0–2 | 不满足或没有证据 |

价格分（示例公式）：`价格分 = 10 × 最低有效落地 TCO ÷ 本方落地 TCO`。一票否决项不进打分。

### 27.3 评标审核清单（定标前由采购以外的一人复核，财务或内审均可）

| 阶段 | 检查项 | 是/否 |
| :--- | :--- | :---: |
| 发包前 | 寻源策略单已批，方式与档位一致（§23.5） | |
| | 邀请 ≥3 家，名单有资审依据；没有用"未进高风险名单"当准入条件（§25.1） | |
| | 评审办法和权重在发包时已写定 | |
| 发包与答疑 | 所有入围方同一时间收到同一份文件 | |
| | 答疑书面发给所有入围方，隐去提问方 | |
| 递交与开启 | 截止后收到的响应未接收，或按须知处理并留记录 | |
| | 开启时至少 2 人在场并签字；T3 以上技术、商务分开开启 | |
| 评审 | 评审人逐人签 COI 声明，有冲突的已回避（§25.4） | |
| | 先过一票否决，再打分 | |
| | 评审人先独立打分再讨论；同一项分差 ≥3 分的写了理由 | |
| | 落地 TCO 按同一口径算，汇率版本注明 | |
| | 降本基线已由财务 BP 确认（§6.2） | |
| 谈判与定标 | 每轮谈判有书面记录，没有向一家透露另一家报价 | |
| | 定标结果与评分一致；不一致的写了理由并经 DOA 审批 | |
| | 关联方已走关联交易流程（§7.3） | |
| | 未中选方已书面通知 | |
| 归档 | 全套文件归档，审计抽样 5 分钟内能调出（§22.2） | |

### 27.4 围标串标的预警信号【通行】

报价总价或单价高度接近或呈固定比例；多家响应文件格式、错别字、联系人、电话、地址或 IP 相同；同一家公司的关联方同时投标；中标方把工作分包给落选方；轮流中标。命中任一项：暂停评审，转风控合规核查（§10）。

---

## 28. 泰国、日本属地细则（适用前请当地税务、法务确认）

在这两国有主体或向这两国供应商采购时用。新加坡、马来西亚、中国的规则见 §8（vendor）和 §24（methods）。

### 28.1 泰国

| 事项 | 要点 | 对采购的影响 | 来源 |
| :--- | :--- | :--- | :--- |
| 租购与融资租赁监管 | 当地租购或分期法规可能把非银行的租购、租赁业务纳入央行或金融监管，监管方可设利率和费用上限、做现场检查 | 业务落入监管时，外包合同要能配合监管后续出的外包或催收细则 | 以当地监管公告和律所意见为准，用前核对 |
| 催收 | 《催收法》B.E. 2558（2015）：催收业务须登记（第 5 条）；联系时间工作日 8:00–20:00、节假日 8:00–18:00（第 9 条第 2 项）；不得联系债务人以外的人或向他人披露债务（第 8 条、第 11 条）；不得冒充法院、政府或律师（第 12 条）；违规最高监禁 5 年、罚款 50 万泰铢（第 41 条） | 催收外包资审必查登记；合同写联系时段、话术、录音和即时解约权 | 内政部公布的英文译本（泰文为准） |
| 预提税（付给境外公司） | 境外公司未在泰经营的，服务费、特许权、利息、租金等按 15% 源泉扣缴并为终局税；股息 10%；次月 7 日内用 Por Ngor Dor 54 申报缴纳 | 比价按落地 TCO（§8，vendor）；有税收协定时索要税收居民证明 | 泰国政府门户（税务厅资料，2020-11 更新） |
| 增值税 | 法定 10%，以皇家法令降为 7%；内阁 2026 年批准再延至 2027-09-30（媒体与事务所报道） | 泰国主体从境外买服务要自行申报缴纳增值税（Por Phor 36）；金融主体进项能否抵扣问税务 | 媒体报道，以税务厅公告为准 |
| 个人数据 | 《个人数据保护法》B.E. 2562 | 处理借款人数据的供应商签 DPA；跨境传输条款 | 本轮未读原文 |

进入新国家时的采购包先做（以泰国为例）：办公与 IT、获客、客服与催收（先查登记）、收车与处置、车险经纪。

> **1.5.0 更正与补充**（原文保留不删；核对日期 2026-12-12；不是法律或税务意见，落地前请当地法务、税务确认）
>
> - 租购与融资租赁：皇家法令 2025-06-05 刊宪、2025-12-02 生效，汽车与摩托车租购、租赁法人纳入《金融机构业务法》；BOT 规则 2025-12-03 刊宪，大部分 2026-06-01 生效，含利率上限与"使用第三方服务商"条款；另有 Notice 51/2569（2026-11-01 生效）；第 2 号修订草案征求意见至 2026-12-24。见 §44.2（regional）。
> - 增值税 7%：Royal Decree No.807 于 2026-08-20 刊宪，延至 2027-09-30（来源为非官方报道，仍待税务厅原文）。
> - 个人数据：PDPA 第 37(4) 条泄露 72 小时内报告、第 40 条处理者通知控制者、第 28–29 条跨境、罚则见 §44.3（regional），依据为非官方英译。

### 28.2 日本

| 事项 | 要点 | 对采购的影响 | 来源 |
| :--- | :--- | :--- | :--- |
| 《中小受托交易适正化法》（简称"取适法"，原《下请法》） | 2026-01-01 起施行；按资本金或新增的员工人数判断适用（制造、修理、特定运输：委托方 >300 人、受托方 ≤300 人；信息成果物与服务：100 人）；须书面或邮件写明内容、价款、付款日和方式；收货后 60 日内付款；禁止对方要求协商时拒绝协商、单方定价；禁止用票据付款；交易记录保存 2 年；违规最高罚款 50 万日元 | 小规模主体作为委托方适用的概率低【推断，按员工人数和资本金核对】；但向小供应商采购服务时按此写付款条件，不压价不拖款 | 日本政府宣传门户 2025-11 文章 |
| 自由职业者法 | 受托方是自由职业者时优先适用该法 | 外包给个人时另查 | 同上 |
| 预提税（付给境外法人） | 人的劳务提供对价、工业产权和著作权使用费、贷款利息、不动产租金 20.42%；利息等 15.315%；税收协定可减免，付款前一天前提交《租税条约届出书》 | 软件授权、境外咨询的报价按税后比 | 国税厅税务问答 No.2884（2026-04-01 现行法令） |
| 消费税 | 标准税率 10%；金融主体利息收入一般免税，进项抵扣受限【推断，问税务】 | 不可抵扣部分计入 TCO | 本轮未读原文 |
| 个人信息跨境 | 《个人信息保护法》第 28 条：向境外第三方提供须事先取得本人同意，除非对方所在国被认定为同等水平（如欧盟）或对方有等同措施的体系（合同或 APEC CBPR 认证）；委托境外供应商处理数据也算向境外第三方提供；用"等同措施"时至少每年确认一次（第 28 条第 3 款）；境内委托方的监督义务（第 25 条）照样适用 | 用境外云、境外客服或外包的合同要写用途限制、安全措施、分包限制、泄露报告 | 个人信息保护委员会《外国第三方提供编》指引（2025-12 修订） |

> **1.5.0 更正与补充**（原文保留不删；核对日期 2026-12-12；不是法律或税务意见，落地前请当地法务、税务确认）
>
> - 取適法人数门槛按 JFTC 资料写为"製造委託等 300 人／役務提供委託等 100 人"；程序开发、运送、仓储、信息处理类委托可能落在资本金 3 亿日元／员工 300 人档（约 85%，待核实），不宜笼统写"信息成果物 100 人"。
> - "违规最高罚款 50 万日元"针对明示义务、记录保存、报告或检查妨碍等程序违规（金额待核实）；禁止行为的后果是 JFTC 劝告与公表。
> - 新增"特定運送委託"；禁止用票据支付；电子记录债权或保理须保证到期前可拿到全额现金；迟延利息年 14.6%。见 §43.4（regional）。
> - 消费税反向征收只适用于课税売上割合低于 95% 的一般课税企业；免税事业者进项过渡措施见 §8（vendor）补充。
> - APPI 2026 修法 2026-07-17 公布、2 年内施行：引入课征金、重构受托处理者义务（第 58 条之 2 合同特例）、简化泄露报告。见 §43.3（regional）。
> - 经济安保：基幹インフラ事前审查（2024-05-17 起），被指定事业者的设备采购与维护委托有 30 日至 4 个月的审查期与供应链披露要求。见 §43.2（regional）。

---

## 29. P2P / SRM 系统选型

结论【推断】：前 6–12 个月用台账和现有 ERP 跑通流程（§16 模板），受管支出和单量起来后再选系统，上系统时机在第 9–12 个月的概率 60%。

### 29.1 什么时候该上系统（满足 3 条以上）

- 每月 PO 超过约 200 张，或活跃供应商超过约 300 家【示例阈值】
- 三个以上法人主体要统一审批流和供应商主数据
- 审计或内审对审批留痕、三单匹配提出问题
- 台账维护每周超过一天人力
- 需求部门因为找不到入口或审批慢而绕开采购（无 PO 付款持续不降）

### 29.2 方案类型对比（十分制，产品名只作示例，入围前以官网和书面报价核实）

| 类型 | 示例 | 功能完整 | 多主体多币种 | 上线快 | 成本低 | 与现有 ERP 集成 | 综合 |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| ERP 自带采购模块 | 现有 ERP 的采购与应付模块 | 6 | 7 | 7 | 8 | 10 | **7.6** |
| 轻量申请到付款工具 | Zip、Procurify、Precoro 一类 | 6 | 6 | 9 | 7 | 6 | **6.8** |
| 套件型寻源到付款 | SAP Ariba、Coupa、Oracle 一类 | 10 | 9 | 3 | 3 | 7 | **6.4** |
| 国内 SRM | 国内厂商 | 7 | 4 | 6 | 7 | 6 | **6.0** |

读法：以海外多主体为主的公司，国内 SRM 的多币种、多语言、海外数据驻留要单独验证；套件型功能最全但实施周期和费用最高。

### 29.3 选型流程（沿用 SRM 实施方法：现状→蓝图→测试→上线）

| 阶段 | 产出 | 关口 |
| :--- | :--- | :--- |
| 现状梳理 AS-IS | 现有流程图、痛点清单、单量与供应商数 | CFO 确认要解决的前 3 个问题 |
| 目标蓝图 TO-BE | 12 步流程（§22）落到系统的范围；必须项与加分项 | IT、财务、法务签字 |
| RFP | 按 §27 文件包；必须项一票否决；演示脚本用本公司真实场景（脱敏） | 3 家以上入围 |
| 试用与测试 UAT | 关键场景：多主体审批、例外单、三单匹配、关联方标记、预算校验 | 关键用户签字 |
| 上线与优化 | 分主体上线；上线 90 天复盘 | PO 覆盖率、审批时长、无 PO 付款数 |

### 29.4 必须项（任一不满足即否决）

多法人、多币种、多语言；可配置的分级审批（对应 §23.5）；供应商主数据与资审状态；PO、收货、发票三单匹配或与 ERP 对接完成匹配；审计日志不可改；数据驻留与安全认证（ISO 27001 或 SOC 2 Type II）；数据导出与退出（§11.4）。

---

## 15. 新任采购负责人 90 天计划

目标：90 天内交出 CFO 签发的采购章程、全口径支出基线（全部法人主体）、一批可确认的快速降本、主政策 v1 与一个试点品类。每月末与 CFO 对一次。

### 15.1 工作方向优先级（十分制，示例；看到内部数据后重排）

| 方向 | CFO 关注 | 金额 | 见效快 | 可确认降本 | 可控 | 综合 | 定位 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| 0. 采购架构与制度（章程、分级授权、需求审查） | 9 | 7 | 6 | 6 | 8 | **7.2** | 地基，与方向 1 同步 |
| 1. 全口径支出透视 + CFO 月度一页纸 | 9 | 6 | 9 | 7 | 9 | **8.0** | 快赢 |
| 2. 云与 AI 成本管理 + 关联交易上限跟踪 | 9 | 7 | 7 | 8 | 7 | **7.6** | 快赢 |
| 3. 续约台账，清掉自动续约与无上限调价 | 6 | 6 | 8 | 8 | 9 | **7.4** | 快赢 |
| 4. 资产处置、拍卖、催收按回收率付费（适用时） | 8 | 9 | 5 | 6 | 6 | **6.8** | 全年旗舰 |
| 5. 新市场落地采购包（可复制到后续国家） | 8 | 6 | 6 | 5 | 7 | **6.4** | 跟业务节奏 |
| 6. 内控：DOA、三单匹配、反拆单、审计问题清零 | 7 | 3 | 6 | 4 | 7 | **5.4** | 底线工作 |

对应章节：方向 0 → §5；1 → §6、§7；2 → §12；3 → §11.5；4 → §13；5 → §10；6 → §9。

### 15.2 Day 1–30 摸底与授权

| 动作 | 产出 | 依赖 |
| :--- | :--- | :--- |
| 填公司画像九项（core §1） | 本地 `private_config/company-profile.md` | CFO、法务、公司秘书 |
| 起草采购章程，请 CFO 签发 | 章程（§5.3） | CFO、法务 |
| 与 CFO 书面确认降本口径、考核基线、确认时点、汇率版本、需求管理和回收改善是否计入 | 一页确认纪要 | CFO、FP&A |
| 拿 12 个月 AP、公司卡与报销、云和 SaaS 账单、合同清单（全部主体） | 支出透视初版 | 财务、各国 Finance |
| 拿 DOA、关联方名单、上年审计管理建议书 | 控制差距清单 | 公司秘书、合规、内审 |
| 查即将到期的关联方协议、续约状态与年度上限 | 上限台账首行 | 公司秘书、IT |
| 访谈各主体负责人及新市场筹备团队 | 需求与痛点清单 | 属地负责人 |
| 建续约台账，标出 180 天内到期合同 | 续约台账 | 法务、各业务负责人 |

### 15.3 Day 31–60 快速见效

- 从支出透视选 3–5 个机会：金额大、180 天内到期、竞争充分（典型：云与 SaaS、大模型 API、媒体投放、商旅、办公与 IT）。
- 每个机会进机会清单，先请财务 BP 认基线，再谈判；签约后开确权单。
- 找 2–3 个分散采购导致多付的实例，写成一页"为什么要改"。
- 发第一份 CFO 月度一页纸。
- 有资产处置或催收外包的，与风控、贷后约定回收率付费的数据口径，做第一版测算（`scripts/recovery_model.py`）。

### 15.4 Day 61–90 搭体系

- 发布主政策 v1：分级授权、需求单、No PO No Pay；选一个品类试点。
- 发布四大品类策略（各一页：支出、供应商结构、杠杆、12 个月路线图、降本区间）。
- 建立五部门联审机制：触发阈值、评审周期、签字模板。
- 云与 AI 成本管理进入月度节奏。
- 回收率付费试点方案报 CFO 和风控审批（适用时）。
- 新市场落地采购包：办公、IT、获客、客服/催收、收车与处置，每项列候选供应商和资审模板。

### 15.5 CFO 对齐清单

1. 章程范围与授权，尤其各职能主体的支出是否全部纳入
2. 降本定义、基线、确认时点；需求管理与回收改善是否计入
3. 采购在新市场进入中的角色和参与时点
4. 采购系统现状与预算（是否上 P2P 系统）
5. 汇报节奏与格式（月度一页纸、季度复盘）
6. 与各国 Finance、法务、IT、风控的协作边界

