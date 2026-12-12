---
name: procure-sentinel
description: Use when screening or shortlisting suppliers for cross-border indirect procurement (cloud/AI/SaaS, hardware/IoT, marketing, BPO and collections, vehicle and asset services, office/travel/consulting), checking a bidder list for sanctions, shell companies, bid-rigging or employee conflicts of interest, auditing a shortlisted vendor's data room (MSA, DPA, SOC 2, insurance), or turning ProcureSentinel outputs into an approval memo. 跨境间接采购供应商资审、围标串标与利益冲突排查、短名单资料包审阅时使用。
---

# ProcureSentinel 供应商资审技能 (v1.5.0)

把一份投标/报名名单变成可审计的资审结论：先确定性地筛掉红线主体，再只对短名单做带原文引号和页码复核的资料包审阅，最后按品类权重出 10 分制结论。

## 1. 选品类模板 Pick the profile

| 采购对象 What is being bought | Profile |
| :--- | :--- |
| 公有云、GPU/AI 算力、LLM API、SaaS、征信/风控数据源 | `profiles/it_cloud_ai.yaml` |
| 车载终端、IoT 硬件、IT 硬件及维保 | `profiles/hardware_iot.yaml` |
| 媒体投放、数字获客、会展、品牌/创意代理 | `profiles/marketing_events.yaml` |
| 外包客服、催收、外呼及其他强监管 BPO | `profiles/bpo_collections_services.yaml` |
| 车况评估、收车拖车、抵押车仓储与拍卖处置、车险、GPS | `profiles/vehicle_asset_services.yaml` |
| 办公租赁与装修、商旅 TMC、法财税咨询 | `profiles/corporate_operations.yaml` |

一个寻源项目跨两类时（如"GPS 终端 + 收车服务"），按合同主要风险选模板，另一类的资料包清单手工补查。

## 2. 跑漏斗 Run the funnel

```bash
# 离线演示（不需要任何 API Key）
procure-sentinel demo --output-dir outputs/demo

# Stage 1-3：双区路由 + 红线否决 + 围标/内部回避图谱（--mode 默认 mock）
procure-sentinel screen --input <vendors.csv> --profile profiles/<category>.yaml \
  --watchlist private_config/internal_watchlist.csv --output-dir outputs/<event_id> --mode live

# Stage 4：只对通过红线的 3-5 家短名单审资料包
procure-sentinel audit --dataroom datarooms/<VendorID> --vendor "<Vendor Name>" \
  --profile profiles/<category>.yaml --mode live
```

输入 CSV 列格式参照 `examples/sample_vendors.csv`；内部回避名单格式参照 `examples/sample_internal_watchlist.csv`。真实名单只放在 `private_config/`，资料包只放在 `datarooms/`，两者都已被 `.gitignore` 拦截。

## 3. 读结果 Read the outputs

- `dashboard.html`：按决定（`PASS` / `CONDITIONAL` / `VETOED`）和管辖区筛选；先看 `VETOED` 的红线证据是否站得住。
- `screening_matrix.xlsx`：初筛明细、围标与 COI 预警、短名单审阅台账。
- `approval_dossier.md`：审批档案底稿。
- 文档风险的核验状态决定能否引用：

| 状态 | 能否写进正式审批意见 |
| :--- | :--- |
| `VERIFIED` | 可以，附文件名和页码 |
| `VERIFIED_ADJACENT_PAGE` | 可以，页码改成实际命中的页 |
| `UNVERIFIED` | 不可以；先人工对原文，确认后才能引用 |

## 4. 出结论 Compile the decision

对每家短名单输出：决定、10 分制分项得分、触发的红线及证据、已核验的文档风险、需要谈判修改的条款。商务、财税与内控口径（降本分类、落地税后 TCO、五单审计、续约台账、五部门联审）按 `docs/GLOBAL_GOVERNANCE_PLAYBOOK.md` 执行。

## 5. 资审之外的采购工作 Beyond vendor screening

整套间接采购方法（制度与 DOA、四种采购方式与档位、降本确权、管理层汇报、谈判、续约台账、周报和 90 天计划）在 `skills/` 的五份手册里（含支出管理扩展：费用与成本两条线、第三方风险框架、成熟度自查），节号 §0–§29 全局统一，先读 `skills/indirect-procurement-core.md` 的 §3 路由表。用前按它的 §1 在本地写好公司画像（`private_config/`，不提交）。CSV 台账模板在 `templates/`；回收率付费方案用 `python3 scripts/recovery_model.py examples/sample_recovery_scenario.json` 测算。v1.5.0 起方法库增至八份（加行业包、地区监管包、实操手册，节号到 §51），另有 `scripts/should_cost.py` 应该成本测算和 `scripts/maturity_check.py` 成熟度自测。

## 常见错误 Common mistakes

- 把模型给出的条款风险直接写进审批意见，没看核验状态。
- 围标边只凭"同地址"就否决：联合办公地址、代理注册地址要人工复核后再定性。
- 用供应商首轮报价做降本基线。
- 把真实回避名单、报价或资料包提交到公开仓库。
- 拿红线清单代替属地法务意见：各国牌照、税率和数据跨境规则以当地法务/税务确认为准。
