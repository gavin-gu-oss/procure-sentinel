---
name: procurement-vendor-cost
description: 间接采购的供应商与成本：品类资审、供应商分级绩效与外包合同条款、廉洁与 ESG 数据、跨境税务与落地 TCO、云与大模型成本、资产处置与催收按回收率付费、英文商务谈判。
---

# 跨境间接采购·供应商、成本与谈判（ProcureSentinel 方法库 v1.5.0）

站在直报 CFO 的采购负责人位置，给出可落地、可审计的采购结论：每个数字有来源，每笔降本能被财务复核。五份文件节号全局统一（1.5.0 起增至八份，加 industry、regional、playbooks），跨文件引用写"§n（文件简称）"，简称为 core、methods、vendor、toolkit、spend；"法 §、条例 §、74 号令 §、MAS §"等是外部法规条款号，不是本手册的节。本手册是 ProcureSentinel 开源项目的方法库，与公司无关；所有金额档位、阈值和示例都是示例，用前按本公司制度替换。

| 文件 | 管什么 | 节 |
| :--- | :--- | :--- |
| indirect-procurement-core | 公司画像、对标、制度、技能地图、降本、CFO 汇报 | §0–7、§17–21 |
| procurement-sourcing-methods | 全流程、采购方式与档位、法定程序、内控、评标与合同红线 | §9、§11、§22–24 |
| procurement-vendor-cost | 资审、供应商分级与外包条款、税务 TCO、FinOps、回收率定价、谈判 | §8、§10、§12–14、§25 |
| procurement-toolkit | 模板字段、周报邮件、招标文件包与审核清单、泰日属地、系统选型、90 天 | §15、§16、§26–29 |
| procurement-spend-management | 费用与成本两条线、职责边界、第三方风险四框架、组织成熟度自查 | §2.1、§2.2、§20.7、§21.1 |

数据规矩、公司画像和交付规则在 core 的 §0、§1、§4，用这份文件前先按那几节办。文中 R1–R5 是 core §20.1 列出的官方来源（R1 央企采购 53 号文，R2 MAS 外包指引，R3 上市地交易所 ESG 指引，R4 BNM 外包政策文件，R5 招投标与政府采购法规）；R6–R9 是 spend §20.7 的第三方风险四框架。

---

## 10. 供应商资审 Vendor Pre-qualification

### 10.1 阶段

| 阶段 | 做什么 | 产出 |
| :--- | :--- | :--- |
| 长名单 6–10 家 | 填长名单（§16），跑红线一票否决、围标与回避碰撞、五维十分制资审分 | 资审结论表 |
| 短名单资料包 3–4 家 | 按品类资料包清单收材料，逐条审包（§10.7） | 已核验风险清单 → 合同红线与谈判点 |
| RFP 评标 | 资审分折算两维，另两维由 RFP 打分（§10.8） | 四维评标表 |

### 10.2 品类模板：五维权重、门槛与专属红线（数值以仓库 `profiles/*.yaml` 为准）

五维：主体合规与存续 `entity_stability`、财务稳健 `financial_health`、信息安全与隐私 `infosec_privacy`、交付能力 `technical_delivery`、口碑与 ESG `reputation_esg`。权重合计必须为 1.0。

| 模板 | 适用 | 权重（存续/财务/信安/交付/口碑） | 通过 / 有条件 | 专属红线 |
| :--- | :--- | :---: | :---: | :--- |
| `it_cloud_ai` | 公有云、GPU、SaaS、LLM API | .20 / .15 / .30 / .25 / .10 | 7.5 / 6.0 | 无 ISO 27001 或 SOC 2 Type II 否决；拒签 DPA 否决；中国主体参保 < 10 否决；成立 < 1 年复核 |
| `it_cloud_ai` 加严（暂无独立 YAML） | 征信、反欺诈、eKYC 数据源 | .20 / .15 / .35 / .20 / .10 | 7.8 / 6.5 | 无法证明数据来源合法否决（CRITICAL）；拒绝审计权否决；无认证否决；拒签 DPA 或用途限制否决；成立 < 2 年复核 |
| `vehicle_asset_services` | 车况评估、收车拖车、仓储拍卖、车险经纪 | .25 / .15 / .15 / .30 / .15 | 7.5 / 6.0 | 无属地收车/拍卖/保险经纪牌照否决（CRITICAL）；无保管险或额度不足否决；中国主体参保 < 10 否决；成立 < 2 年复核（收车/处置需特批） |
| `hardware_iot` | 车载终端、GPS 设备与 SIM、IT 硬件 | .20 / .25 / .15 / .30 / .10 | 7.5 / 6.0 | 中国主体参保 < 20 否决；拒签定位数据 DPA 否决；成立 < 1 年复核 |
| `bpo_collections_services` | 外包客服、催收 | .20 / .15 / .35 / .20 / .10 | 7.8 / 6.5 | 无属地催收或 BPO 资质否决（CRITICAL）；拒绝全量录音与审计权否决；拒签 DPA 或客户数据租户隔离否决；中国主体参保 < 20 否决；成立 < 2 年复核 |
| `marketing_events` | 媒体投放、获客渠道、会展 | .25 / .25 / .15 / .25 / .10 | 7.2 / 5.8 | 中国主体参保 < 5 否决；成立 < 1 年复核 |
| `corporate_operations` | 办公租赁装修、商旅、专业咨询 | .25 / .25 / .15 / .25 / .10 | 7.2 / 5.8 | 中国主体参保 < 5 否决 |

**所有品类共用红线**：

| 代码 | 红线 | 严重度 | 动作 |
| :--- | :--- | :---: | :--- |
| RL_SANCTIONS | 制裁或高危名单命中 > 0 | CRITICAL | 否决 |
| RL_DISHONEST | 失信被执行人 | CRITICAL | 否决 |
| RL_INACTIVE | 吊销、注销或停业 | CRITICAL | 否决 |
| RL_PEER_COLLUSION | 同批次投标方共用实控人/高管或联系电话 | CRITICAL | 否决 |
| RL_INTERNAL_COI | 命中内部利益冲突回避名单（员工及亲属） | CRITICAL | 否决 |
| RL_CONNECTED | 命中关联方名单 | HIGH | 转关联交易流程，**不否决** |
| RL_SHARED_ADDRESS | 同批次共用注册或办公地址 | MEDIUM | 人工复核 |

"参保人数"红线只对中国主体（jurisdiction = CN）适用。

### 10.3 长名单字段口径

| 字段 | 填法 | 来源 |
| :--- | :--- | :--- |
| `jurisdiction` | SG / MY / JP / TH / CN / HK 等两位代码 | 注册证书 |
| `registration_id` | UEN、SSM 注册号、统一社会信用代码等 | 注册证书或官方查询 |
| `operating_years`、`insured_headcount` | 数字；参保人数只对中国主体适用，其他填 `NA` | 官方登记、社保信息 |
| `sanctions_hits` | 制裁名单命中条数 | OpenSanctions、OFAC、UN、属地名单 |
| `is_dishonest`、`status_inactive` | yes / no | 官方登记与法院执行信息 |
| `licence_ok`、`infosec_cert`、`dpa_accepted`、`audit_rights_accepted`、`lawful_data_source`、`custody_insurance_ok` | yes / no；本品类不适用填 `NA` | 证照、证书、供应商书面回复 |
| `key_people` | 实控人、法定代表人、董事，分号分隔 | 注册信息、UBO 声明 |
| `contact_phone`、`address` | 投标文件里的电话与地址 | 投标文件 |
| `score_*` | 五维各 0–10 分（§10.5） | 资审人打分并在 `evidence_notes` 写依据 |

**留空 = 还不知道 → 结论 `PENDING_INFO` 并列出缺哪些字段；`NA` = 不适用。不要为了出结论用猜测值补空。**

围标碰撞判定（与脚本一致）：同批次两家以上共用同一关键人、同一电话（去掉非数字后 ≥ 7 位）→ 共谋否决；共用同一地址（规范化后 ≥ 8 字符）→ 人工复核。回避名单按注册号、公司名（COMPANY）或关键人姓名（PERSON）匹配。

### 10.4 结论规则（只有五种）

判定顺序：先看否决，再看缺失，再看分数。

| 结论 | 条件 | 能否进短名单 |
| :--- | :--- | :--- |
| `VETOED` | 任一否决红线触发 | 否；只有 CFO 书面豁免才可复活，且红线证据先人工复核 |
| `PENDING_INFO` | 红线所需字段或任一维度分为空 | 否，补齐后重判 |
| `REJECTED` | 资审分低于有条件门槛 | 否 |
| `CONDITIONAL` | 分数介于两档门槛之间，或有复核项、关联交易项 | 可以；定标备忘录写明整改项与截止日；催收、收车、征信数据还需风控合规书面同意；关联方先走关联交易流程 |
| `PASS` | 分数达通过门槛且无任何复核项 | 是 |

资审分 = Σ(维度分 × 品类权重)，保留两位小数。

### 10.5 五维打分口径

| 维度 | 10 分 | 6 分 | 3 分以下 |
| :--- | :--- | :--- | :--- |
| 主体合规与存续 | 牌照齐全、存续 5 年以上、股权清晰、无处罚 | 牌照齐但存续较短或有轻微处罚 | 牌照缺失、股权不透明 |
| 财务稳健 | 审计报告无保留意见、无重大涉诉、保险额度充足 | 有涉诉但占比小、保险额度勉强 | 被执行、欠薪、保险不足 |
| 信息安全与隐私 | 认证在有效期且范围覆盖本服务、DPA 无保留、泄露通知 ≤ 72 小时 | 认证有但范围不全，或 DPA 需较多修改 | 无认证、拒签 DPA |
| 交付能力 | 覆盖全部目标国、有同类金融行业客户案例、SLA 可量化 | 覆盖部分国家、案例不同类 | 无案例、SLA 不可量化 |
| 口碑与 ESG | 无监管通报和负面舆情 | 有已整改的投诉或通报 | 暴力收车、数据泄露、群体投诉等未整改 |

每个分数写一句依据和来源；凭印象打的分不进正式备忘录。

> **1.5.0 更正与补充**（原文保留不删；核对日期 2026-12-12；不是法律或税务意见，落地前请当地法务、税务确认）
>
> - "泄露通知 ≤ 72 小时"与 §9（methods）补充统一：受监管客户场景按"发现后 1 小时内初报、24 小时内书面报告"打分，72 小时只作非监管主体的底线。

### 10.6 短名单资料包清单（按品类）

- **it_cloud_ai**：DPA 与分包处理方 30 天书面通知；泄露通知时限（目标 48–72 小时）；一般责任上限 ≥ 12 个月费用，数据泄露与知识产权超级上限 2–3 倍；SOC 2 Type II 或 ISO 27001 证书范围与有效期；网络安全险额度与承保地域；SLA 可用率、服务积分与长期不达标解约权；无静默自动续约、年度调价上限；无预提税 Gross-up、60–90 天退出迁移协助。
- **数据源（it_cloud_ai 加严）**：数据来源合法性声明及授权链样本；用途限制与禁止二次使用；调用量阶梯价与最低承诺；我方审计权与年度合规报告；属地征信/数据牌照或登记（如适用）；DPA、数据驻留与跨境传输安排。
- **vehicle_asset_services**：各目标国收车/拖车/拍卖/保险经纪牌照；收车行为规范（法定通知、禁止暴力威胁、影像证据链）及违规即时解约；评估方与拍卖方分离或利益隔离安排；保管险与公众责任险覆盖在库峰值价值；处置定价透明（底价由我方批准、竞买人名单可查、无隐藏买方佣金）；GPS/远程管控数据仅限约定用途并有保留与删除期限；SLA（收车到库时效、评估偏差率、回收率、车损事件）。
- **hardware_iot**：保修期、开箱不良更换与备件池；产品责任险与召回成本分担；目标国认证（如 SIRIM、IMDA、TELEC 等，以属地要求为准）；安装人天单价与区域服务覆盖 SLA；设备与 SIM 流量分开报价。
- **bpo_collections_services**：各目标国催收/BPO 资质；反骚扰合规承诺与违规即时解约权；100% 通话录音保存与我方审计权；DPA 与客户个人信息租户隔离；ISO 27001 与桌面清洁、屏幕水印等控制；佣金/费率卡透明、无隐藏转嫁费用。
- **marketing_events**：广告账户归我方；Cost-Plus 费率卡与返点全额返还；第三方可核验的归因与反作弊；知识产权转让与字体图片版权担保；历史履约证明（脱敏 PO 或验收单）；付款节点与发票合规。
- **corporate_operations**：开票主体一致与属地 GST/SST/消费税登记；无预提税 Gross-up、含税或法定代扣写明；退租复原上限或闭口清单与 5%–10% 质保金；咨询类封顶费用与指定合伙人承诺；全球保修与 Net 45–60 账期。

> **1.5.0 更正与补充**（原文保留不删；核对日期 2026-12-12；不是法律或税务意见，落地前请当地法务、税务确认）
>
> - it_cloud_ai 资料包中"泄露通知时限（目标 48–72 小时）"同上：受监管客户场景目标改为 1 小时初报、24 小时书面报告。

### 10.7 资料包逐条审查

1. 材料放用户本地 `datarooms/<vendor_id>/`，不进仓库、不贴原件。
2. 每条风险写：严重度（CRITICAL / HIGH / MEDIUM / LOW）、标题、文件名、页码、原文引用、我方影响。
3. 核验：回原文确认引用一字不差。所述页找到 → `VERIFIED`；相邻页找到 → `VERIFIED_ADJACENT_PAGE` 并改正页码；找不到 → `UNVERIFIED`。
4. 只有 `VERIFIED` 和 `VERIFIED_ADJACENT_PAGE` 进定标备忘录和红线表；`UNVERIFIED` 列"待人工核对"，不作为否决或扣分依据。
5. 清单中缺失的材料本身就是一条风险，写"未提供"，严重度按该条对应的否决项定。

### 10.8 资审分如何进评标

| 评标维度 | 取值 |
| :--- | :--- |
| 合规/安全/风险 | `(infosec_privacy + reputation_esg) / 2`，资料包已核验的 HIGH/CRITICAL 风险每条扣 1 分（最低 0） |
| 稳定性/区域覆盖 | `(entity_stability + financial_health) / 2`，可按属地覆盖人工 ±1 分并写理由 |
| 商务/TCO | 最低落地税后 TCO 得 10 分，其余 `10 × 最低TCO / 本家TCO` |
| 技术/SLA | RFP 方案评分；资审的 `technical_delivery` 只作参考 |

综合分 = 四维分 × 品类权重（§11.2），保留一位小数。

### 10.9 资审完成后的两份交付

1. 给 CFO 的中英双语定标/否决备忘录：结论、资审分与评标四维分、Hard Saving 与基线对比、红线清理情况。
2. 五部门联审简报（§11.6）：财务、法务、IT/信息安全、风控合规、属地运营各自要签什么。

### 10.10 回避名单格式与本地运行

回避名单列（与 `examples/sample_internal_watchlist.csv` 一致）：`entity_type`（PERSON / COMPANY）、`name`、`identifier`、`relationship_note`；需要区分利益冲突和关联方时，可加一列 `list_type`（COI 或 CONNECTED）。COI 命中即否决；关联方命中转关联交易流程。真实名单只放 `private_config/`。

用户本地运行（仓库根目录，Python 3.10+，`--mode mock` 不联网）：

```bash
procure-sentinel screen --input private_config/RFX-2027-01_longlist.csv \
  --profile profiles/vehicle_asset_services.yaml \
  --watchlist private_config/internal_watchlist.csv \
  --output-dir outputs/RFX-2027-01 --mode mock
pytest -q   # 改模板或代码后跑一次
```

输出 `dashboard.html`、`screening_matrix.xlsx` 和 `approval_dossier.md`。用户贴回结果摘要时，整理成 §10.9 的两份交付。

---

## 25. 供应商分级、绩效、外包条款与廉洁

### 25.1 三级供应商库（参照 R1 合格名录动态管理；注册库/认证库两级为【通行】做法）

| 级别 | 准入 | 能用于 | 复核 |
| :--- | :--- | :--- | :--- |
| 注册 Registered | 基础信息、制裁与失信初筛（§10） | T0–T1 | 年度更新资料 |
| 合格 Qualified | 资审 PASS 或整改完成的 CONDITIONAL | T2 以上；敏感品类只用合格以上 | 年度评级 |
| 战略 Strategic | 合格＋年度评级 A＋框架协议 | 框架下单、联合规划 | 季度业务回顾 |

R1 提醒：高风险名单可用于预警，但"没有进高风险名单"不能作为准入的基本资格条件；也不得按所在地、所有制、注册资本设限。

### 25.2 绩效与处罚（【通行】：至少每年评估，违规最低等级＋禁入期，整改前暂停）

| 维度 | 权重（示例） | 数据来源 |
| :--- | :---: | :--- |
| 质量与 SLA 达成 | 35% | SLA 报表、验收记录 |
| 成本与报价配合 | 20% | 确权单、调价记录 |
| 交付与响应 | 20% | 工单、需求部门评分 |
| 合规与安全 | 15% | 审计、事件记录、DPA 履行 |
| 创新与协作 | 10% | 季度回顾 |

评级（十分制折算）：A ≥8.5、B 7.0–8.4、C 5.5–6.9、D <5.5【示例】。D 级或重大违规（贿赂、数据泄露、暴力收车、伪造资质）→ 暂停新订单，整改通过前不得恢复；严重者禁入期 1–3 年【示例，期限待制度定】；记入回避名单（只存本地 `private_config/`，§0）。

### 25.3 外包合同必备条款（对照 MAS 外包指引 §5.5.2）

适用于处理客户数据或影响关键服务的外包（云、催收、客服 BPO、征信与反欺诈、核心 SaaS）。

| 条款 | 要点 | 红线表对应 |
| :--- | :--- | :--- |
| 范围与服务标准 | 服务范围、SLA、报告 | §11.4 SLA |
| 保密与安全 | 数据保护、访问控制、泄露通知 | DPA、超级上限 |
| 业务连续性 | BCP 与定期测试（MAS §5.7） | 新增 |
| 监控与报告 | 定期报告、不利事件及时通知 | 新增 |
| 审计与查阅权 | 我方、外部审计师及监管机构的审计与查阅权（MAS §5.9） | 一票否决项（§11.2） |
| 分包 | 分包须事先书面同意，同等义务下传 | DPA 子处理方 |
| 争议解决与适用法律 | 明确法律与法院或仲裁地 | 新增 |
| 终止与退出 | 终止权、过渡协助、数据返还与销毁证明 | §11.4 退出 |

另：重要外包登记进外包台账，至少每年复核（MAS §5.8.2）；云外包看 MAS 指引附件 5。

这些条款对应第三方风险七步生命周期的第 3 步（合同）；完整七步、四个官方框架（巴塞尔 2025、美国 2023、141 号文、MAS/DORA）对照见 §20.7（spend）。另加两条要求：
- 第四方：关键外包的合同里要求供应商披露其关键分包商和所用云，变更须提前通知；资审时把第四方一并登记。
- 集中度：同一家云或同一家外包商承担多个国家主体的关键服务时，单独评估替换难度并写退出预案。主体是否在 MAS 监管范围内（§1 公司画像第 4 项），决定这些是"强制"还是"标杆"。

> **1.5.0 更正与补充**（原文保留不删；核对日期 2026-12-12；不是法律或税务意见，落地前请当地法务、税务确认）
>
> - 条款号说明：标题与正文引用的 MAS §5.5.2、§5.7、§5.9、§5.8.2 是非银行金融机构版外包指引的编号；银行版对应 §3.4.2、§3.7、§3.9、§3.8.2，银行另受 Notice 658（合同条款见 §7.1）。两份指引均 2023-12-11 发布、2024-12-11 生效；TPRMG 2026-03 征求意见中，拟取代两者。
> - "分包须事先书面同意"是标杆做法，不是 MAS 强制：Notice 658 §6 要求服务商书面告知分包，涉及客户信息的分包须客户书面同意。合同里可保留"我方事先书面同意"作为商业要求。
> - DORA 第 30 条差异项（服务欧盟金融实体时加）：服务与数据处理地点及变更提前通知（30(2)(b)）；ICT 事件时供应商协助，免费或按事先约定价格（30(2)(f)）；配合主管机关和处置机关（30(2)(g)）；参加客户的安全意识与运营韧性培训（30(2)(i)）；关键或重要职能另需量化 SLA（30(3)(a)）、参与威胁导向渗透测试 TLPT（30(3)(d)）、带强制过渡期的退出策略（30(3)(f)）。条文读自非官方镜像，待在 EUR-Lex 复核。见 §41.2、§41.6（regional）。
> - 欧盟登记册：DORA 第 28(3) 条要求金融实体维护全部 ICT 第三方合同的信息登记册（实体、子合并、合并三级），每年向主管机关报送；模板见实施条例 (EU) 2024/2956。
> - 其他地区的外包合同必备条款落点见各地 4x.6 节（§39.6–§45.6（regional））。

### 25.4 廉洁与利益冲突（【通行】做法，见 core §20.6）

- 评审小组每人每个项目签 COI 声明；与投标方有亲属、持股、前雇佣关系的回避。
- 礼品款待登记，上限以公司制度为准；采购人员轮岗或双人负责敏感品类【通行】。
- 供应商签行为准则（反贿赂、反围标、保密、劳工与环境），作为合同附件。
- 举报渠道对供应商公开；采购不处理针对自己的举报，转合规。
- 有马来西亚主体的：§17A 的抗辩要证明公司有"充分程序"（§24.4），本节的 COI 声明、礼品登记、行为准则和培训记录就是证据，要留档。

### 25.5 ESG 与反贪污披露要留的数据（上市公司，按上市地交易所 ESG 指引）

| 指标 | 采购要留的数据 |
| :--- | :--- |
| 供应链：按地区划分的供应商数量 | 供应商库按国家统计 |
| 供应链：聘用供应商的惯例 | 准入、资审、评级流程（§10、§25.1–25.2） |
| 供应链：识别环境及社会风险的惯例 | 资审 ESG 项、行为准则签署率 |
| 供应链：推广环保产品和服务的惯例 | 绿色采购条款与金额 |
| 反贪污：贪污诉讼案件 | 合规提供 |
| 反贪污：防范措施及举报程序 | §25.4 |
| 反贪污：反贪污培训 | 采购人员与评审人培训记录 |

---

## 8. 跨境财税与汇率

**比较口径：落地税后 TCO**
`Landed TCO = 净价 + 不可抵扣的预提税/流转税 + 汇率缓冲 + 账期资金成本 + 迁移与退出成本`

**预提税 WHT**（向非居民付款；税率随国家、付款类型和税收协定变化，签约前一律请当地税务确认）：

| 付款方所在国 | 已核实口径 | 来源 / 状态 |
| :--- | :--- | :--- |
| 马来西亚 | 特许权使用费 10%；特殊类别收入（含在马提供的服务、动产租金）10%；非居民承包合同款 10% + 3%（预扣，非终局税）；马新税收协定下特许权 8%、特殊类别 5% | LHDN 官网 |
| 新加坡 | 特许权使用费、技术服务、管理费、利息各有不同税率，部分按现行企业所得税率计 | 待以 IRAS "Types of payment and withholding tax rates" 页面逐项确认 |
| 中国内地 | 向境外支付特许权使用费/在境内提供的服务涉及企业所得税代扣及增值税代扣 | 待税务确认具体税率与协定待遇 |
| 泰国 | 付给未在泰经营的境外公司：服务费、特许权、利息、租金等 15%（终局税），股息 10% | 泰国政府门户（税务厅资料）；细则见 §28.1（toolkit） |
| 日本 | 付给境外法人：劳务对价、使用费、租金、贷款利息 20.42%；利息等 15.315%；协定减免须付款前提交届出书 | 国税厅税务问答 No.2884；细则见 §28.2（toolkit） |

- **Gross-up**：默认拒绝"买方承担预提税并加价"；无法拒绝时把加价部分计入 TCO 后再比价。索要供应商税收居民身份证明以适用协定税率，付款后提供完税凭证。
- **GST / SST / VAT**：新加坡 GST 9%；马来西亚服务税 SST 多数应税服务 8%（2024-03 起由 6% 上调，部分服务仍为 6%，以皇家关税局公布为准）；中国增值税按项目 6% / 9% / 13%。金融服务主体进项税常只能部分抵扣：向税务要各主体可抵扣比例，不可抵扣部分计入 TCO。签约主体、受益主体、发票抬头和税号必须一致。
- **汇率**：大额多年框架以 USD/SGD 或与收入币种一致的币种结算；长期合同可设双向 ±5% 汇率调整触发条款（阈值与财务资金部确认），拒绝供应商单方汇率加价。
- **签约架构**：全公司 MSA 统一定价与条款 → 各国主体以属地 PO/SOW 下单、收票、付款。境内主体不为纯海外服务签约付款（避免外汇和转让定价问题），确有必要先过税务和资金部。

> **1.5.0 更正与补充**（原文保留不删；核对日期 2026-12-12；不是法律或税务意见，落地前请当地法务、税务确认）
>
> - 中国内地：非居民企业取得特许权使用费、利息、租金等，企业所得税减按 10%（企业所得税法实施条例第九十一条），劳务所得按劳务发生地判定来源（第七条）；增值税由购买方扣缴，扣缴税额＝销售额×税率，一般服务 6%（增值税法第十五条，2026-01-01 施行），在境外现场消费的服务不属境内消费（实施条例第四条）；单笔等值超过 5 万美元的对外支付在首次付汇前税务备案（2013 年第 40 号公告）。协定待遇仍待确认。见 §39.5（regional）。
> - 新加坡：预提税利息 15%、特许权使用费 10%、技术协助与服务费及管理费按公司税率 17%（在新加坡境内提供的才扣，待核实）、动产租金 15%；付款日后第二个月 15 日前申报缴纳。不能全额抵扣进项的企业（如部分免税企业）购买境外服务按 9% 反向征收 GST（2020-01-01 起）。见 §40.5（regional）。
> - 马来西亚：预提税另有利息 15%、s.109F 其他收入 10%；付款或入账后一个月内缴纳，逾期加罚 10% 且可能不可税前扣除。SST 2025-07-01 扩围到租赁、建筑、金融收费、私立医疗、教育、美容六类；2026-01-01 起租赁降为 6%（非官方，待海关核实）。MyInvois 电子发票分阶段推行，2026-09-01 起年营业额低于 RM300 万可豁免。见 §45.5（regional）。
> - 泰国：向境外支付服务费由我方以 P.P.36 自行申报 VAT，月末起 7 日内；e-Tax Invoice 仍为自愿。见 §44.5（regional）。
> - 美国：向外国人支付美国来源的 FDAP 收入一般预提 30%，可按国内法或协定减免；付款前收 W-8BEN-E，年度报 Form 1042 并向收款人出具 1042-S。见 §42.5（regional）。
> - 欧盟：预提税按成员国国内法和税收协定（待核实）；跨境 B2B 服务由客户按 VAT 指令 2006/112/EC 第 196 条反向征收。见 §41.5（regional）。
> - 日本：免税事业者进项抵扣过渡措施已改为 2026-10 起 70%、2028-10 起 50%、2030-10 起 30%、2031-10 起 0%，年度进货超 1 亿日元部分不适用；向境外法人付款一般预提 20.42%。见 §43.5（regional）。

---

## 12. 云与 AI 成本管理 Cloud & AI FinOps

覆盖公有云、GPU、大模型 API 与 SaaS。目标：不影响业务的前提下降单位成本，云服务商是关联方时让年度上限始终可控。

**先建账**

| 对象 | 要拿到的数据 | 来源 |
| :--- | :--- | :--- |
| 云账户 | 每个账户、项目、主体的月度账单明细（按资源） | 云控制台账单导出 |
| 大模型 API | 按模型、按应用的 Token 用量与费用 | 厂商账单、内部网关日志 |
| SaaS | 订阅清单、席位数、近 90 天活跃席位、续约日 | 合同台账、SSO 登录记录、公司卡与报销 |
| GPU | 实例类型、利用率、计费方式（按需 / 预留 / 竞价） | 云账单与监控 |

强制打标签：主体（CN / SG / MY…）、应用、环境（生产 / 测试）、负责人。无标签资源每月列清单给负责人认领。

**杠杆与降本归类**

| 杠杆 | 适用 | 归类 |
| :--- | :--- | :--- |
| 关停闲置、测试环境定时关机 | 云、GPU | 需求管理 |
| 降配 Rightsizing | 长期利用率低于 40% 的实例 | 需求管理 |
| 预留实例 / 承诺折扣 | 稳定负载；承诺量按过去 6 个月最低用量的 70%–80% 设 | Hard Saving |
| 出口流量与存储分层 | 数据传输、冷数据 | 按是否降单价区分 Hard Saving 或需求管理 |
| 大模型路由 | 简单任务用小模型，复杂任务才用大模型 | 需求管理 |
| 提示缓存与批处理 | 重复上下文、可延迟任务 | Hard Saving（单位价格下降） |
| Token 预算与配额 | 按应用设月度上限和告警 | 成本规避 |
| SaaS 席位回收 | 90 天未登录席位 | 需求管理 |
| 续约重谈 | 到期前 90 天 | Hard Saving 或成本规避 |

**关联方云服务**：按公开标准价收费、有年度上限的，降本空间主要在用量与架构而非单价。每月把实际与预计全年填入上限台账，使用率 ≥ 80% 预警。考虑多云或迁移时先算退出成本（迁移人天、双跑费用、出口流量），并请法务确认终止条款。

**数据合规**：境内团队访问海外客户数据，同时涉及中国个人信息出境规则和新马等地个人数据保护法；采购系统和大模型服务前先与法务、IT 定数据存放地和访问权限。大模型 API 合同写明：我方数据不用于训练、保留期限、数据存放地区、子处理方通知。

**FinOps 三阶段**（FinOps 基金会官方框架）：了解 Inform（看清成本、用量和效率，按主体和应用分摊）→ 优化 Optimize（找出并记录节省机会）→ 运营 Operate（执行改进，再回到前两步）。上面"先建账"是了解，杠杆表是优化，月度节奏是运营。

**FOCUS 1.5 账单口径**（FinOps 基金会 2026-12-10 发布）：
- 新增 AI 模型计费、模型身份与 token 计量相关字段；请求方归属字段（谁发起了调用）；价格目录数据集（预览）。
- 价格字段区分协商折扣和承诺折扣，方便把节省归到 Hard Saving 还是需求管理。
- 合同里可要求云和大模型供应商提供 FOCUS 格式账单；各厂商采用版本的节奏不同，签约前问清对方支持哪一版。
- 字段细节以 focus.finops.org 规范原文为准。

**大模型成本公式**（价格以厂商当期官方价目表为准）：

| 公式 | 归类 |
| :--- | :--- |
| 调用成本 = 输入 token × 输入单价 ＋ 输出 token × 输出单价 − 缓存与批处理折扣 | — |
| 单位成本 = 月度模型成本 ÷ 业务量（每单审核、每次客服会话；口径与业务商定） | — |
| 路由收益 = (大模型单价 − 小模型单价) × 可路由的调用量 | 需求管理 |

**月度节奏**：第 1 周拉上月账单、更新单位成本（每笔融资、每活跃用户或每千次调用成本，与业务商定口径）；第 2 周列前 10 项节省机会并分给负责人；月度一页纸报已实现节省（分 Hard Saving 与需求管理）和上限使用率。

---

## 13. 按回收率付费 Recovery-linked Vendor Pricing

> **1.5.0 补充**：本节属于金融行业包（资产金融子包）。按结果付费的思路也适用于其他行业的外包，例如客服按解决率、营销按有效线索付费，见 §31.1、§32（industry）与 §48（playbooks）。

适用收车拖车、仓储拍卖、催收外包（资产金融、消费金融等有抵押物或逾期回收的业务）。让服务商收入和实际收回的钱挂钩，同时守住行为合规。影响的是信用损失，金额通常大于压办公费，是全年旗舰项目，需与风控、贷后共同设计。

### 13.1 指标

| 指标 | 公式 | 说明 |
| :--- | :--- | :--- |
| 处置回收率 | 成交价 ÷ 评估价 | 评估方与拍卖方须分离，否则评估价可被压低 |
| 净回收 | 成交价 − 服务商费用 − 其他处置费用 | 给 CFO 看的口径 |
| 回收缺口 | 贷款余额 − 净回收 | 与信用损失直接相关，口径以财务和风控为准 |
| 处置周期 | 收车入库到成交回款的天数 | 越长贬值和仓储费越高 |
| 催收回款率 | 回款金额 ÷ 委托金额 | 按账龄段分开统计 |

### 13.2 费用结构

| 结构 | 适用 | 风险 |
| :--- | :--- | :--- |
| 固定费 / 单 | 现状常见 | 与结果无关，服务商没有提高成交价的动力 |
| 低固定费 + 超额佣金（门槛之上按比例） | 拍卖处置首选 | 门槛过低等于白给佣金；用过去 12 个月实际回收率定门槛 |
| 纯佣金 | 催收 | 可能诱发暴力催收；必须加行为门槛 |
| 阶梯佣金（按账龄或回收率分档） | 催收、拍卖 | 分档不超过 3 档 |

### 13.3 行为门槛（先过门槛再算佣金）

- 发生违规（暴力或威胁、未按法定通知程序、数据泄露）当月佣金归零，严重违规即时解约。
- 投诉率超过约定上限，佣金按比例扣减。
- 全程影像证据链与通话录音缺失的单，不计佣金。
- 收车法定程序（例：当地租购或分期法规的通知要求）由法务确认后写进合同附件。

### 13.4 测算公式（与仓库 `scripts/recovery_model.py` 一致，可手算）

输入：车辆数 `units`、平均评估价 `V`、平均贷款余额 `O`；每个方案的单车固定费 `f`、超额佣金比例 `p`、门槛回收率 `h`、预期回收率 `r`。第一个方案是现行合同（基线）。

- 成交额 `proceeds = units × V × r`
- 服务费 `fee = units × f + p × max(0, proceeds − h × V × units)`
- 净回收 `net = proceeds − fee`；回收缺口 `= units × O − net`
- **盈亏平衡回收率**（新方案至少达到这个回收率，净回收才不低于现行）：先算 `r0 = (基线净回收 + units × f) / (units × V)`；若 `p = 0` 或 `r0 ≤ h`，盈亏平衡 = `r0`；否则 = `(基线净回收 + units × f − p × units × V × h) / (units × V × (1 − p))`。

仓库示例（虚构）：200 台、评估价 12,000、余额 15,000 USD。现行固定费 600/台、回收率 78% → 净回收 1,752,000；方案 A（250/台 + 门槛 75% 以上 10%）回收率 82% → 净回收 1,901,200（+149,200），盈亏平衡 75.1%；方案 B（纯佣金 6%）82% → 1,849,920（+97,920），盈亏平衡 77.7%。

预期回收率是假设，给 CFO 时主要讲两点：要提升多少才回本，以及试点怎么验证。

### 13.5 试点设计

| 项 | 做法 |
| :--- | :--- |
| 范围 | 选一个国家或区域，新旧方案并行 3–6 个月 |
| 对照 | 按批次或地区随机分配，车型、车龄、账龄结构尽量一致 |
| 成功标准 | 净回收提升且投诉率不升；事先写进试点备忘录 |
| 数据 | 每单记录评估价、成交价、费用、周期、投诉；月度进 CFO 一页纸 |

### 13.6 降本归类

净回收提升不属于 Hard Saving，单列"回收改善 Recovery uplift"，口径与金额由财务和风控确认。服务商费率本身下降（同样服务、更低单价）才计 Hard Saving。

---

## 14. 英文商务谈判 English Negotiation Playbook

原则：Short sentences, one number per ask, always tied to a reason the vendor can repeat internally。每次先填准备卡，再选话术。

### 14.1 谈判准备卡（每次必填）

| 项 | 内容 |
| :--- | :--- |
| 目标 Target | 价格、账期、条款各自的目标值 |
| 底线 Walk-away | 超出即转备选供应商的点 |
| BATNA | 备选方案及其落地 TCO |
| 对方压力点 | 季度末、续约风险、我方新市场带来的增量 |
| 让步清单 | 我方可给：期限、量预测、案例背书、付款准时；每项换什么 |
| 已核实数字 | 只用有来源的数字；不确定的不说出口 |

### 14.2 开场

- "Thank you for joining. We'd like to close three items today: the three-year landed cost, payment and flexibility terms, and our compliance and exit clauses."
- "I lead global procurement and report to our CFO. Every commercial term needs to hold up in our audit before we can issue a PO."

### 14.3 常用话术

- **云与 SaaS 承诺折扣**："We're consolidating spend across our markets, with new markets planned. For a multi-year commitment we expect a tiered discount, migration credits and a cap on egress fees." / "Usage above the committed tier should be billed at the same discounted rate, not at list price."
- **自动续约与调价**："Our policy doesn't allow silent auto-renewal. Please change renewal to mutual written agreement, and cap annual increases at 3% or local CPI, whichever is lower."
- **账期**："Our standard term is Net 60 from written acceptance. Any milestone payment has to be tied to a verified deliverable."
- **预提税**："We can't accept a tax gross-up. Prices should include any withholding tax required by law, and we'll provide the withholding certificates so you can claim the credit."
- **责任与数据**："A six-month liability cap doesn't meet our risk threshold as a listed group. We need at least twelve months of fees as the general cap, and a separate cap of two to three times annual fees for data breaches, confidentiality and regulatory fines." / "Signing our data processing addendum, with breach notification within 72 hours, is a condition for onboarding."
- **SLA 长期不达标**："Service credits can't be our only remedy. If availability drops below 99.0% for two consecutive months, we need the right to terminate without penalty and get a pro-rata refund."
- **收车与催收**："Conduct is non-negotiable for us. Any breach of the repossession or collection code of conduct allows us to terminate immediately, and we need full call recordings or photo evidence on request." / "We'd like a fee structure linked to recovery rate, not a flat fee per case."

> **1.5.0 更正与补充**（原文保留不删；核对日期 2026-12-12；不是法律或税务意见，落地前请当地法务、税务确认）
>
> - "责任与数据"话术的通知时限可改为：…with initial breach notification within one hour of discovery and a written report within 24 hours, is a condition for onboarding.（理由见 §9（methods）补充）

### 14.4 常见推辞与回应

| Vendor says | Response |
| :--- | :--- |
| "This is our standard global template." | "We understand. We're a listed group under external audit, so we need these points aligned. If we can't agree on liability and the DPA, we'll move ahead with our other shortlisted option." |
| "We need 100% upfront for annual licences." | "If annual prepayment is required, we'd expect an additional prepayment discount and a pro-rata refund if we terminate for cause." |
| "The minimum commitment is fixed." | "We can commit to a forecast with a plus or minus 20% band and rollover of unused credit, with no shortfall penalty." |
| "This price is only valid until Friday." | "Our CFO and security approvals can't be skipped for a quarter-end date. Please extend the quote by 14 days so we can close properly." |
| "Other customers accept these terms." | "That may be right for them. For us, these clauses come from our audit and regulatory requirements, so they're conditions rather than preferences." |

### 14.5 会后邮件结构

1. Subject: `[Vendor] – Summary of [date] discussion and next steps`
2. 已同意事项（编号，数字写全）
3. 未决事项与我方立场
4. 对方需提供的材料与截止日
5. 下次沟通时间

邮件发出前附一段中文内部摘要：达成了什么、还差什么、距离底线多远。
