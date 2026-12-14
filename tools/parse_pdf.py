# -*- coding: utf-8 -*-
"""从《复习资料（已加页码）.pdf》解析题库并生成 js/data.js。

用法:
    pip install pypdf
    python tools/parse_pdf.py "复习资料（已加页码）.pdf"

PDF 中每道题的格式为:
    [单选题/多选题/判断题][难度 2][作业;考试]
    题干（答案）。        # 答案写在题干末尾的全角括号内，如（C）、（AB）、（对）
    A.选项A
    B.选项B
    C.选项C
    D.选项D
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent.parent
HEADER_RE = re.compile(r"\[(单选题|多选题|判断题)\]\[难度 \d+\]\[[^\]]*\]")
ANSWER_RE = re.compile(r"（([A-D对错]{1,5})）。")
OPTION_RE = re.compile(r"^([A-D])[.．、]\s*(.*)$")
TYPE_MAP = {"单选题": "single", "多选题": "multi", "判断题": "judge"}


def extract_pages(pdf_path):
    reader = PdfReader(str(pdf_path))
    pages = []
    for i, page in enumerate(reader.pages):
        text = page.extract_text() or ""
        # 去掉页面最上方的页码行
        text = re.sub(r"^\s*\d+\s*\n", "", text, count=1)
        pages.append((i + 1, text))
    return pages


def parse_questions(pdf_path):
    pages = extract_pages(pdf_path)
    marked = "".join("\n<<<PAGE %d>>>\n%s" % (p, body) for p, body in pages)
    matches = list(HEADER_RE.finditer(marked))
    answers = []
    for i, m in enumerate(matches):
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(marked)
        block = marked[start:end]
        pm = re.findall(r"<<<PAGE (\d+)>>>", marked[:start])
        page = int(pm[-1]) if pm else 1
        qtype = TYPE_MAP[m.group(1)]
        block = re.sub(r"\n<<<PAGE \d+>>>\n", "\n", block)
        am = ANSWER_RE.search(block)
        if not am:
            raise ValueError("第 %d 页附近有题目缺少答案标记: %r" % (page, block[:120]))
        raw_answer = am.group(1).strip()
        stem = block[:am.start()].replace("\n", "").strip()
        stem = re.sub(r"\s+", "", stem)
        rest = block[am.end():]
        lines = [ln.strip() for ln in rest.splitlines() if ln.strip()]
        options = []
        if qtype == "judge":
            options = [["A", "对"], ["B", "错"]]
            if raw_answer == "对":
                answer = ["A"]
            elif raw_answer == "错":
                answer = ["B"]
            else:
                raise ValueError("第 %d 页判断题答案异常: %r" % (page, raw_answer))
        else:
            current = None
            for ln in lines:
                om = OPTION_RE.match(ln)
                if om:
                    if current:
                        options.append(current)
                    current = [om.group(1), om.group(2).strip()]
                elif current:
                    current[1] += ln
            if current:
                options.append(current)
            answer = list(raw_answer)
            if [o[0] for o in options] != ["A", "B", "C", "D"]:
                raise ValueError("第 %d 页题目选项异常: %r" % (page, options))
            if any(a not in "ABCD" for a in answer):
                raise ValueError("第 %d 页题目答案异常: %r" % (page, raw_answer))
        answers.append({
            "type": qtype,
            "stem": stem,
            "options": options,
            "answer": answer,
            "page": page,
        })
    return answers


def load_corrections():
    """判断题答案为“错”时的订正解析（按题目 id 索引）。"""
    path = ROOT / "tools" / "judge_corrections.json"
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def to_data(parsed):
    corrections = load_corrections()
    out = []
    for idx, q in enumerate(parsed, 1):
        item = {
            "id": idx,
            "type": q["type"],
            "stem": q["stem"],
            "options": q["options"],
            "answer": q["answer"],
            "source": "《复习资料（已加页码）》第 %d 页" % q["page"],
            "category": "军事理论",
            "excerpt": "",
        }
        if q["type"] == "judge" and q["answer"] == ["B"] and str(idx) in corrections:
            item["explain"] = corrections[str(idx)]
        out.append(item)
    return out


def main():
    pdf_path = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "复习资料（已加页码）.pdf"
    if not pdf_path.exists():
        sys.exit("找不到 PDF: %s" % pdf_path)
    parsed = parse_questions(pdf_path)
    data = to_data(parsed)
    data_js = "var QUESTIONS = " + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n"
    dst = ROOT / "js" / "data.js"
    dst.write_text(data_js, encoding="utf-8")
    counts = Counter(q["type"] for q in data)
    print("已生成: %s" % dst)
    print("题目总数: %d (单选 %d / 多选 %d / 判断 %d)" % (
        len(data), counts["single"], counts["multi"], counts["judge"]))


if __name__ == "__main__":
    main()
