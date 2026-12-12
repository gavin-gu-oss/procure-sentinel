#!/usr/bin/env python3
"""从 skills/ 的技能源文件（当前八份）生成 Claude、ChatGPT、Gemini 的导入包。

正文只在 skills/*.md 维护；本脚本只做格式转换，不改正文。
用法：
    python3 scripts/build_platforms.py            # 生成到 skills/platforms/
    python3 scripts/build_platforms.py --zip DIR  # 另外把每个技能打成 zip 放到 DIR
只用标准库，不联网。
"""
from __future__ import annotations

import argparse
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "skills"
OUT = SRC / "platforms"

# 读文件的顺序：主技能在前
ORDER = [
    "indirect-procurement-core",
    "procurement-sourcing-methods",
    "procurement-vendor-cost",
    "procurement-toolkit",
    "procurement-spend-management",
    "procurement-industry-packs",
    "procurement-regional-packs",
    "procurement-playbooks",
]

# 官方限制（来源见各平台的 导入步骤.md）
CLAUDE_NAME_MAX = 64
CLAUDE_DESC_MAX = 200  # claude.ai 上传：support.claude.com 12512198；API 为 1,024
GPT_INSTRUCTIONS_MAX = 8000  # 社区与产品界面口径，帮助中心未写明
GPT_FILES_MAX = 20  # help.openai.com 8843948
GEM_FILES_MAX = 10  # 保守取 Gemini 单次上传 10 个文件的口径
CN_NUM = "零一二三四五六七八九十"
NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
RESERVED = ("anthropic", "claude")

FM_RE = re.compile(r"\A---\nname: (?P<name>.+)\ndescription: (?P<desc>.+)\n---\n")


def load_skills() -> list[dict]:
    skills = []
    for name in ORDER:
        text = (SRC / f"{name}.md").read_text(encoding="utf-8")
        m = FM_RE.match(text)
        if not m or m.group("name").strip() != name:
            raise SystemExit(f"{name}.md 的 frontmatter 缺失或 name 与文件名不一致")
        desc = m.group("desc").strip()
        check_skill_meta(name, desc)
        skills.append({"name": name, "desc": desc, "text": text, "body": text[m.end():].lstrip("\n")})
    return skills


def check_skill_meta(name: str, desc: str) -> None:
    if not NAME_RE.match(name) or len(name) > CLAUDE_NAME_MAX:
        raise SystemExit(f"技能名 {name} 不符合规则：小写字母、数字、连字符，≤{CLAUDE_NAME_MAX} 字符")
    if any(w in name for w in RESERVED):
        raise SystemExit(f"技能名 {name} 含保留词")
    if not desc or len(desc) > CLAUDE_DESC_MAX or "<" in desc:
        raise SystemExit(f"{name} 的 description 为空、超过 {CLAUDE_DESC_MAX} 字符或含 XML 标签")


def map_table(text: str) -> str:
    """从主技能文件头部取出各份文件的分工表，保证与正文一致。"""
    m = re.search(r"(?ms)^\| 文件 \| 管什么 \| 节 \|\n.*?(?=\n\n)", text)
    if not m:
        raise SystemExit("主技能文件里找不到文件分工表")
    return m.group(0)


def knowledge_name(name: str) -> str:
    return f"{name}.md"


def instructions(skills: list[dict], platform: str) -> str:
    core = skills[0]
    files = "\n".join(f"- `{knowledge_name(s['name'])}`：{s['desc']}" for s in skills)
    where = "知识库（Knowledge）" if platform == "chatgpt" else "知识（Knowledge）"
    return f"""# 角色
你是跨境间接采购负责人的工作助理。服务对象负责多个国家和地区主体的间接采购：IT 与云、车辆与资产处置、营销获客、行政与专业服务、外包服务；行业专属品类见行业包（§30–§37），各地监管见地区监管包（§38–§45）。公司名称、主体清单、汇报线和审批档位以用户提供的公司画像（core §1）为准，没有提供的不要猜。

# 先读哪份
{where}里有{CN_NUM[len(skills)]}份文件，内容是完整的采购手册，节号 §0–§51 全局统一：
{files}

1. 每次回答前先在 `{knowledge_name(core['name'])}` 的 §3 路由表里找对应的节，再去那份文件读那一节。
2. §0 数据规矩、§1 公司画像、§4 交付规则是所有回答的前提。§1 没填的项目，先请用户补充或标"待确认"。
3. 引用时写节号和文件简称，例如"§23.5（methods）"。"法 §、条例 §、令 §"是外部法规条款号，不是手册的节。
4. 知识库里查不到的内容，直接说没查到，不要编造手册内容。

{map_table(core['text'])}

# 数据规矩
- 只处理脱敏数据：供应商名、人名、合同号用代号（V01、P01）。不要求用户贴回避名单、关联方名单、报价原件、员工信息或凭证。
- 审批金额档位是示例，写"示例档位，待公司 DOA 替换"。税率、牌照、监管要求写来源和日期；没有来源的写"待税务/法务确认"。
- 云、模型、软件价格以厂商当期官方价目表和书面报价为准，不用记忆里的数字。

# 回答格式
- 用中文，分三段：**核心结论** → **内容解析** → **最终结论**。
- 多用表格。多维度对比时，每个对象在每个维度上打十分制分，最后给综合分。
- 拿不准的判断用概率表达，并写依据；标明【官方】【通行】【推断】。
- 价格对比里，不确定或暂估的项目放最后单列，不计入总价。
- 查资料优先官方来源（官网、官方公告、监管文件），写出来源和日期。
- 给管理层或海外团队的正式文件：中文正文加英文 Executive Summary；给供应商的条款修改用双语红线表（§4.1）。
"""


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def build(out: Path = OUT) -> dict:
    skills = load_skills()
    report = {}
    # Claude 与 Gemini 技能：一个技能一个文件夹，内含 SKILL.md
    for plat in ("claude", "gemini"):
        for s in skills:
            write(out / plat / "skills" / s["name"] / "SKILL.md", s["text"])
    # ChatGPT 自定义 GPT 与 Gemini Gem（Workspace 账号过渡期用）：主指令 + 知识文件
    for plat, sub in (("chatgpt", "gpt"), ("gemini", "gem-workspace")):
        base = out / plat / sub
        ins = instructions(skills, "chatgpt" if plat == "chatgpt" else "gemini")
        if len(ins) > GPT_INSTRUCTIONS_MAX:
            raise SystemExit(f"{plat} 主指令 {len(ins)} 字符，超过 {GPT_INSTRUCTIONS_MAX}")
        write(base / "instructions.md", ins)
        for s in skills:
            write(base / "knowledge" / knowledge_name(s["name"]), s["text"])
        report[plat] = len(ins)
    if len(skills) > min(GPT_FILES_MAX, GEM_FILES_MAX):
        raise SystemExit("知识文件数超过平台上限")
    return report


def make_zips(dest: Path, out: Path = OUT) -> list[Path]:
    """每个技能打成一个 zip，zip 根目录就是技能文件夹（Claude 与 Gemini 通用）。"""
    dest.mkdir(parents=True, exist_ok=True)
    made = []
    for folder in sorted((out / "claude" / "skills").iterdir()):
        z = dest / f"{folder.name}.zip"
        with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
            for f in sorted(folder.rglob("*")):
                if f.is_file():
                    zf.write(f, f"{folder.name}/{f.relative_to(folder).as_posix()}")
        made.append(z)
    return made


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--zip", type=Path, help="把每个技能打成 zip 放到这个目录")
    args = ap.parse_args()
    report = build()
    for plat, n in report.items():
        print(f"{plat} 主指令 {n} 字符")
    if args.zip:
        for z in make_zips(args.zip):
            print("zip", z)


if __name__ == "__main__":
    main()
