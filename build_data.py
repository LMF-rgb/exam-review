# -*- coding: utf-8 -*-
"""把 D:\\录音纪要\\_整理 的 markdown 解析成 data.js"""
import json, re, pathlib

SRC = pathlib.Path(r"D:\录音纪要\_整理")
OUT = pathlib.Path(__file__).parent / "data.js"

SUBJECTS = [
    dict(id="jpx", name="人体解剖学", short="解剖", color="#e05b5b",
         exam="闭卷 · 简答 40 分 · 案例 20 分", note="01_人体解剖学.md",
         recite="背诵_解剖.md", quiz="题库_解剖.md",
         tip="简答不划重点，表格直接背"),
    dict(id="ggjr", name="骨骼肌肉功能解剖", short="骨骼肌肉", color="#ef8a3c",
         exam="抽题实操 · 摸骨 / 说起止点", note="02_骨骼肌肉功能解剖.md",
         recite="背诵_骨骼肌肉.md", quiz="题库_骨骼肌肉.md",
         tip="随机指一个部位，不看答案先说"),
    dict(id="slx", name="生理学", short="生理", color="#8f6ee0",
         exam="期末 70% · 59 分不提分", note="03_生理学.md",
         recite="背诵_生理.md", quiz="题库_生理.md",
         tip="数字题多，先背数字速记页"),
    dict(id="kf", name="康复医学导论", short="康复", color="#22a06b",
         exam="平时 50% + 期末 50%", note="04_康复医学导论.md",
         recite="背诵_康复.md", quiz="题库_康复.md",
         tip="ICF / 三级预防 / 社区康复是必考"),
    dict(id="sz", name="思想政治理论", short="思政", color="#4a6fa5",
         exam="机考 · 单选 / 多选 / 判断", note="05_思政.md",
         recite="背诵_思政.md", quiz="题库_思政.md",
         tip="先背两个期中大题，作业 12/20 截止"),
    dict(id="ggk", name="英语 · 生涯 · 心理", short="公共课", color="#2196a8",
         exam="英语过程性 80% + 期末 20%", note="06_公共课(英语·生涯·心理).md",
         recite="背诵_公共课.md", quiz="题库_公共课.md",
         tip="作业做完基本稳，语法点少量"),
]


def read(name):
    p = SRC / name
    return p.read_text(encoding="utf-8") if p.exists() else ""


# ---------- 背诵单：| 问 | 答 | ----------
def parse_recite(md):
    sections, cur = [], None
    for line in md.splitlines():
        m = re.match(r"^##\s+(.+)$", line)
        if m:
            cur = dict(name=m.group(1).strip(), cards=[])
            sections.append(cur)
            continue
        if not cur:
            continue
        if not line.strip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 2:
            continue
        q, a = cells[0], "|".join(cells[1:]).strip()
        if q in ("问", "") or re.fullmatch(r"[-: ]+", q):
            continue
        cur["cards"].append(dict(q=q, a=a))
    return [s for s in sections if s["cards"]]


# ---------- 答案区 ----------
def parse_answer_block(lines):
    text = "\n".join(lines).strip()
    # 1-5 BBDDB　6-10 BCABC
    if re.search(r"\d+\s*-\s*\d+\s+[A-Z]", text):
        ans = []
        for a, b, letters in re.findall(r"(\d+)\s*-\s*(\d+)\s+([A-Z]+)", text):
            a, b = int(a), int(b)
            letters = list(letters)
            if len(letters) == b - a + 1:
                ans.extend(letters)
            else:  # 全角空格分隔的 "1 ABC 2 ABC"
                break
        if ans:
            return dict(kind="seq", ans=ans)
    # 1 ABC　2 ABC
    multi = re.findall(r"(?:^|[　\s])(\d+)\s+([A-D]{1,4})(?=[　\s]|$)", text)
    if multi and re.search(r"[　\s]\d+\s+[A-D]", text):
        return dict(kind="multi", ans={int(n): s for n, s in multi})
    # 1 F　2 T
    judge = re.findall(r"(?:^|[　\s])(\d+)\s+([TF])(?=[　\s]|$)", text)
    if judge and re.search(r"[　\s]\d+\s+[TF]", text):
        return dict(kind="judge", ans={int(n): s for n, s in judge})
    # 1. xxx  可能一行排多个（"1. sat　2. hearing …"）
    items = {}
    t2 = re.sub(r"[　\s]+(?=\d+\.\s)", "\n", text)
    for n, body in re.findall(r"^(\d+)\.\s*(.+)$", t2, re.M):
        items[int(n)] = body.strip()
    return dict(kind="lines", ans=items)


def split_sections(md, level=2):
    """按 ## 切分，返回 [(title, [lines])]"""
    parts, title, buf = [], None, []
    for line in md.splitlines():
        m = re.match(r"^##\s+(.+)$", line) if level == 2 else re.match(r"^###\s+(.+)$", line)
        if m:
            if title is not None:
                parts.append((title, buf))
            title, buf = m.group(1).strip(), []
        elif title is not None:
            buf.append(line)
    if title is not None:
        parts.append((title, buf))
    return parts


# ---------- 题目区 ----------
def parse_choice_items(lines):
    text = "\n".join(lines)
    blocks = re.split(r"(?m)^(?=\d+\.\s)", text)
    items = []
    for b in blocks:
        b = b.strip()
        if not b:
            continue
        m = re.match(r"(\d+)\.\s*(.+)", b, re.S)
        if not m:
            continue
        n, body = int(m.group(1)), m.group(2)
        # 找到第一个选项标记 A.
        am = re.search(r"(?<![A-Za-z])A[.、]\s*", body)
        if not am:
            continue
        q = body[: am.start()].strip()
        rest = body[am.start():]
        rest = " ".join(x.strip() for x in rest.splitlines())
        splits = list(re.finditer(r"(?<![A-Za-z])([A-D])[.、]\s*", rest))
        opts = {}
        for i, sm in enumerate(splits):
            end = splits[i + 1].start() if i + 1 < len(splits) else len(rest)
            opts[sm.group(1)] = rest[sm.end():end].strip()
        if len(opts) >= 2:
            items.append(dict(n=n, q=q, opts=opts))
    return items


def parse_numbered_lines(lines):
    text = "\n".join(lines)
    items = []
    for m in re.finditer(r"(?m)^(\d+)\.\s*(.+)$", text):
        items.append(dict(n=int(m.group(1)), q=m.group(2).strip()))
    return items


def type_of(title):
    t = title
    if "多选" in t:
        return "multi"
    if "判断" in t:
        return "judge"
    if "判断" in t:
        return "judge"
    if "填空" in t:
        return "fill"
    if "简答" in t:
        return "essay"
    if "案例" in t:
        return "case"
    if "选择" in t or "单选" in t:
        return "single"
    return "single"


def clean_title(title):
    t = re.sub(r"^[一二三四五六七八九十]+、", "", title)
    t = re.sub(r"[（(].*?[)）]\s*$", "", t).strip()
    return t or title


def parse_quiz(md, sid):
    if sid == "ggjr":
        return parse_practical(md)
    secs = split_sections(md)
    # 找答案区
    q_parts, a_parts = [], []
    in_ans = False
    for title, lines in secs:
        if "答案" in title:
            in_ans = True
            a_parts = split_sections_by_3(lines)
            continue
        if in_ans:
            continue
        q_parts.append((title, lines))
    groups = []
    for idx, (title, lines) in enumerate(q_parts):
        typ = type_of(title)
        ans = None
        if idx < len(a_parts):
            ans = parse_answer_block(a_parts[idx][1])
        g = dict(title=clean_title(title), type=typ)
        if typ in ("single", "multi"):
            items = parse_choice_items(lines)
            if ans:
                for it in items:
                    n = it["n"]
                    if ans["kind"] in ("seq", "lines"):
                        if 1 <= n <= len(ans["ans"]):
                            it["ans"] = ans["ans"][n - 1] if ans["kind"] == "seq" else ans["ans"].get(n)
                    elif ans["kind"] == "multi":
                        it["ans"] = ans["ans"].get(n)
            g["items"] = items
        elif typ == "judge":
            items = parse_numbered_lines(lines)
            amap = ans["ans"] if ans and ans["kind"] == "judge" else {}
            for it in items:
                it["ans"] = amap.get(it["n"])
            g["items"] = items
        else:
            items = parse_numbered_lines(lines)
            amap = ans["ans"] if ans and ans["kind"] == "lines" else {}
            for it in items:
                it["a"] = amap.get(it["n"], "")
            g["items"] = items
        # 统计有效题
        g["items"] = [it for it in g["items"] if it.get("ans") is not None or it.get("a")]
        groups.append(g)
    return groups


def split_sections_by_3(lines):
    parts, title, buf = [], None, []
    for line in lines:
        m = re.match(r"^###\s+(.+)$", line)
        if m:
            if title is not None:
                parts.append((title, buf))
            title, buf = m.group(1).strip(), []
        elif title is not None:
            buf.append(line)
    if title is not None:
        parts.append((title, buf))
    return parts


# ---------- 骨骼肌肉：表格卡片 ----------
def parse_practical(md):
    cards = []
    group = "骨性标志"
    for line in md.splitlines():
        m = re.match(r"^##\s+([A-C]) 组[·\s]*(.+)", line)
        if m:
            group = m.group(2).strip()
            continue
        if not line.strip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 3:
            continue
        if cells[0] in ("#", "") or re.fullmatch(r"[-: ]+", cells[0]):
            continue
        code = cells[0]
        if not re.match(r"[ABC]\d+", code):
            continue
        if len(cells) >= 5:  # 肌肉：编号|名称|起点|止点|功能
            front = f"{code} {cells[1]}"
            back = f"<b>起点</b>：{cells[2]}<br><b>止点</b>：{cells[3]}<br><b>功能</b>：{cells[4]}"
        elif len(cells) == 3:  # 骨性标志/概念：编号|名称|要点
            front = f"{code} {cells[1]}"
            back = cells[2]
        else:
            front = f"{code} {cells[1]}"
            back = " | ".join(cells[2:])
        cards.append(dict(n=code, group=group, q=front, a=back))
    # 按组切成 groups
    groups = []
    for c in cards:
        if not groups or groups[-1]["title"] != c["group"]:
            groups.append(dict(title=c["group"], type="practical", items=[]))
        groups[-1]["items"].append(c)
    return groups


def main():
    data = dict(subjects=[], notes={}, recite={}, quiz={}, built_at="2026-12-01")
    for s in SUBJECTS:
        sid = s["id"]
        data["subjects"].append({k: s[k] for k in
                                 ("id", "name", "short", "color", "exam", "tip")})
        data["notes"][sid] = read(s["note"])
        data["recite"][sid] = parse_recite(read(s["recite"]))
        try:
            data["quiz"][sid] = parse_quiz(read(s["quiz"]), sid)
        except Exception as e:
            print(f"[ERR] {sid}: {e}")
            data["quiz"][sid] = []
    OUT.write_text("window.DATA=" + json.dumps(data, ensure_ascii=False)
                   + ";\n", encoding="utf-8")

    # 统计
    for s in SUBJECTS:
        sid = s["id"]
        rc = sum(len(x["cards"]) for x in data["recite"][sid])
        qtot = 0
        detail = []
        for g in data["quiz"][sid]:
            qtot += len(g["items"])
            detail.append(f'{g["title"][:8]}:{len(g["items"])}')
        print(f'{s["short"]:6s} 背诵 {rc:3d}  题库 {qtot:3d}  [{", ".join(detail)}]')


if __name__ == "__main__":
    main()