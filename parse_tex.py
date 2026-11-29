#!/usr/bin/env python3
"""Read this collection's bilingual TeX structure without executing TeX.

Only the existing manuscript macros are interpreted. Unknown inline commands
are rejected by the HTML renderer rather than silently discarded.
"""
import re

START = re.compile(r"\\hypertarget\{(poem-\d+)\}\{\}")
MACRO = re.compile(r"\\(PoemPairTitle|PairSubtitle|PairSection|PairDate|PairStanza)\b")


def strip_comments(text):
    """Ignore TeX comments, while retaining escaped percent characters."""
    return "\n".join(
        _comment_line(line) for line in text.splitlines()
    )


def _comment_line(line):
    for i, char in enumerate(line):
        if char != "%":
            continue
        backslashes = 0
        j = i - 1
        while j >= 0 and line[j] == "\\":
            backslashes += 1
            j -= 1
        if backslashes % 2 == 0:
            return line[:i]
    return line


def group(text, pos):
    while pos < len(text) and text[pos].isspace():
        pos += 1
    if pos >= len(text) or text[pos] != "{":
        raise ValueError("TeX 参数缺少左花括号 {。")
    begin, depth = pos + 1, 1
    pos += 1
    while pos < len(text):
        if text[pos] == "\\" and pos + 1 < len(text) and text[pos + 1] in "{}%":
            pos += 2
            continue
        if text[pos] == "{":
            depth += 1
        elif text[pos] == "}":
            depth -= 1
            if not depth:
                return text[begin:pos], pos + 1
        pos += 1
    raise ValueError("TeX 参数缺少右花括号 }。")


def verse_lines(text, macro):
    out, pos = [], 0
    pattern = re.compile(r"\\" + macro + r"\b")
    while (match := pattern.search(text, pos)) is not None:
        if text[pos:match.start()].strip():
            raise ValueError("诗节中存在未识别的内容，请检查诗行命令：" + macro)
        value, pos = group(text, match.end())
        if "\n" in value:
            raise ValueError("每个诗行命令的内容须写在同一行：" + macro)
        out.append(value)
    if text[pos:].strip():
        raise ValueError("诗节末尾存在未识别的内容，请检查诗行命令：" + macro)
    return out


def extract_poems(text):
    starts = list(START.finditer(text))
    poems = []
    for i, start in enumerate(starts):
        end = starts[i + 1].start() if i + 1 < len(starts) else len(text)
        chunk = text[start.end():end]
        poem = {"id": start.group(1), "blocks": []}
        pos = 0
        while (match := MACRO.search(chunk, pos)) is not None:
            left, pos = group(chunk, match.end())
            right, pos = group(chunk, pos)
            kind = match.group(1)
            if kind == "PoemPairTitle":
                if "title_zh" in poem:
                    raise ValueError("同一首出现重复标题：" + poem["id"])
                poem["title_zh"], poem["title_en"] = left, right
            elif kind == "PairStanza":
                zh, en = verse_lines(left, "ZHLine"), verse_lines(right, "ENLine")
                if not zh or len(zh) != len(en):
                    raise ValueError("中英诗行数量不配对：" + poem["id"])
                poem["blocks"].append({"type": "stanza", "zh": zh, "en": en})
            else:
                block_type = {"PairSubtitle": "subtitle", "PairSection": "section", "PairDate": "date"}[kind]
                poem["blocks"].append({"type": block_type, "zh": left, "en": right})
        if "title_zh" not in poem or not any(b["type"] == "stanza" for b in poem["blocks"]):
            raise ValueError("诗题或正文缺失：" + poem["id"])
        poems.append(poem)
    if not poems or len({p["id"] for p in poems}) != len(poems):
        raise ValueError("诗作编号缺失或重复；请使用唯一的 poem-01、poem-02 等编号。")
    for language, macro in (("zh", "ZHLine"), ("en", "ENLine")):
        parsed = sum(len(b[language]) for p in poems for b in p["blocks"] if b["type"] == "stanza")
        actual = len(re.findall(r"\\" + macro + r"\{", text))
        if parsed != actual:
            raise ValueError("存在未能识别的诗行：" + macro)
    return poems


def extract_metadata(text):
    title_match = re.search(r"\\newcommand\{\\BookTitle\}", text)
    if not title_match:
        raise ValueError("未找到书名命令 BookTitle。")
    title, _ = group(text, title_match.end())
    if not title.strip():
        raise ValueError("书名不能为空。")
    marker = re.search(r"\\pdfbookmark\[0\]\{[^{}]*\}\{dedication\}", text)
    if not marker:
        return {"book_title": title, "dedication_zh": "", "dedication_en": ""}
    finish = text.find(r"\clearpage", marker.end())
    if finish < 0:
        raise ValueError("献词页缺少 clearpage。")
    leaf = text[marker.end():finish]
    chunks = re.split(r"\\node\[", leaf)[1:]
    if len(chunks) != 2:
        raise ValueError("献词页应保留现有的两个中英 node 文本框。")
    dedications = []
    for chunk in chunks:
        font = re.search(r"\\fontsize\{[^{}]+\}\{[^{}]+\}\\selectfont", chunk)
        if not font:
            raise ValueError("献词的字号与正文标记不完整。")
        end = chunk.find("};", font.end())
        if end < 0:
            raise ValueError("献词文本框缺少结束标记。")
        # Keep the author's deliberate display-line breaks in the website too.
        value = chunk[font.end():end].strip()
        dedications.append("\n".join(part.strip() for part in value.split(r"\\")))
    return {"book_title": title, "dedication_zh": dedications[0], "dedication_en": dedications[1]}


def read_manuscript(source):
    text = strip_comments(source.read_text(encoding="utf-8-sig"))
    return extract_poems(text), extract_metadata(text)
