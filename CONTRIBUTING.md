# 贡献指南 Contributing

欢迎补充行业包、地区监管包、模板和脚本。本仓库是通用方法库，不属于任何公司；请按下面的规矩提交。

English summary at the end.

## 1. 五条硬规矩

1. **只加不删**：已有内容一律保留。发现旧说法过时或有误，在原节后加"更正与补充"块（写明版本号和核对日期），不要直接删改原文。确需删除的，在 PR 里说明理由，由维护者决定。
2. **不放任何公司或个人信息**：不出现真实公司名（作为客户、股东、关联方或业务背景）、员工姓名、个人收入与待遇、内部名单、报价原件、合同号、内部市场数据。示例一律用虚构的 SampleCo、V01、P01。真实邮箱只用 `example.com` 一类示例地址。
3. **每个事实带来源和日期**：法规、税率、监管要求写出来源（优先监管机构、立法机关、税务机关官网）和核对日期，并标状态：【官方·已读原文】【官方·未读全文】【待核实】。拿不准的结论用概率写，例如"约 85%"。
4. **示意数字要标"示意"**：没有出处的阈值、比例、金额写【示意】，不当作行业统计。
5. **节号全局统一**：新节接在现有编号后（当前 §0–§51，新的地区从 §52 往后排），跨文件引用写"§n（文件简称）"。

## 2. 提交前自检

```bash
# 1. 改了 skills/*.md 后重新生成三平台导入包（不要手改 skills/platforms/）
python3 scripts/build_platforms.py

# 2. 跑全部测试（含导入包同步、脚本、去公司化扫描）
python3 -m pytest -q

# 3. 用自己的敏感词表扫一遍（词表放 private_config/sensitive_terms.txt，不进仓库）
python3 tests/test_no_company_info.py
```

`tests/test_no_company_info.py` 也支持用环境变量 `PROCURE_SENTINEL_TERMS` 指向放在仓库外的词表文件。

## 3. 新增内容放哪

| 想加的 | 放在 | 要点 |
| :--- | :--- | :--- |
| 新行业 | `skills/procurement-industry-packs.md` | 沿用"典型品类、主要降本杠杆、主要风险"三块；在 §30.5 选包表加一行 |
| 新地区 | `skills/procurement-regional-packs.md` | 沿用 §38.4 的七段结构与六列表格；在 §38.3 速查表加一列 |
| 新方法或规则 | `skills/procurement-playbooks.md` | 写成"触发 → 动作"，能在表格或系统里跑 |
| 新模板 | `templates/*.csv` | 一行表头加一行虚构示例；在 §51（playbooks）或 §16（toolkit）登记字段 |
| 新脚本 | `scripts/` | 只用标准库；配 `tests/` 单测和 `examples/` 虚构样例 |

改完在 `CHANGELOG.md` 顶部加一条：更新内容、更新原因、更新时间、更新人（只写 GitHub 账号）。

## 4. 不收的内容

- 个人职业规划、求职、待遇谈判等与采购方法无关的内容。
- 只有观点、没有来源的监管或税务结论。
- 依赖付费数据或需要联网才能跑的示例（资审引擎的 live 模式除外）。

---

## English summary

- **Add, do not delete.** Keep existing text. If something is outdated or wrong, add a "correction and supplement" note after the section with the version and check date.
- **No company or personal information.** Use fictional examples (SampleCo, V01, P01) and example email domains only.
- **Every fact needs a source and a date**, preferably from the regulator, legislature or tax authority, plus a status: read in full / official but not read in full / to be verified. Write uncertain conclusions as probabilities.
- **Mark illustrative numbers** as illustrative.
- **Keep section numbers global** (currently §0–§51; new regions start at §52).
- Before a PR: run `python3 scripts/build_platforms.py`, `python3 -m pytest -q`, and the company-information scan with your own local term list (`private_config/sensitive_terms.txt`, or set `PROCURE_SENTINEL_TERMS` to a term file outside the repository).
- Add a `CHANGELOG.md` entry with what changed, why, when, and your GitHub handle.
