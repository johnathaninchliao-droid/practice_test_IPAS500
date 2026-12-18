# -*- coding: utf-8 -*-
"""Generate all 500 Antigravity HTML diagrams from OpenCode verified Markdown,
preserving any existing Antigravity HTML files, and sync to docs/data/extracted/.
"""
import glob
import html
import json
import os
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from antigravity.renderer import render_question_html
from build_opencode_diagrams import (
    EXTRACTED,
    SRC as OPENCODE_MD_SRC,
    normalize_traditional,
    parse_md,
)

ANTIGRAVITY_OUT = Path(EXTRACTED) / "詳解.圖解(antigravity)桌機.手機兩用版"
DOCS_DIAGRAMS_DIR = ROOT / "docs" / "data" / "extracted" / "antigravity-diagrams"
DOCS_INDEX_JS = ROOT / "docs" / "data" / "extracted" / "antigravity_diagram_index.js"
QUESTIONS_JS = ROOT / "docs" / "data" / "extracted" / "questions.js"

SET_NAMES = [
    "114.4-4.第一科",
    "114.4-4.第二科",
    "115.4-1.第一科",
    "115.4-1.第二科",
    "115.4-2.第一科",
    "115.4-2.第二科",
    "115.4-3.第一科",
    "115.4-3.第二科",
    "115.4-4.第一科",
    "115.4-4.第二科",
]


def load_questions_map():
    """Return {(year_term_subject_key, q_num): question_dict} and {set_name: pdf_filename}."""
    txt = QUESTIONS_JS.read_text(encoding="utf-8")
    m = re.search(r"window\.QUESTION_BANK\s*=\s*(\{[\s\S]*\})\s*;?\s*$", txt)
    bank = json.loads(m.group(1))
    pdf_map = {}
    for q in bank["questions"]:
        sf = q.get("source_file", "")
        # e.g. 114年第4-4次初級AI應用規劃師_第一科_...
        ym = re.search(r"(\d{3})年第(\d-\d)次.*_(第一科|第二科)_", sf)
        if ym:
            set_name = f"{ym.group(1)}.{ym.group(2)}.{ym.group(3)}"
            pdf_map[set_name] = sf
    return bank["questions"], pdf_map


def esc(text: str) -> str:
    return html.escape(normalize_traditional(str(text or "").strip()))


def build_q_dict(parsed: dict, q_num: int, set_name: str) -> dict:
    num_str = f"{q_num:02d}"
    title = parsed.get("title") or f"第 {num_str} 題"
    ans = parsed.get("ans") or "A"

    # Stage 1
    scenario = parsed.get("scenario") or parsed.get("stem") or title
    s1_bullets = [esc(scenario)]
    if parsed.get("stem") and parsed.get("stem") != scenario:
        s1_bullets.append(esc(parsed["stem"]))
    s1_pills = [esc(k) for k in parsed.get("keywords", [])[:5]] or [esc(set_name)]

    # Stage 2
    opts = parsed.get("options", {})
    s2_green_bullets = []
    s2_wrong_options = []
    for opt_key in ("A", "B", "C", "D"):
        opt_text = opts.get(opt_key, "")
        if opt_key == ans:
            s2_green_bullets.append(f"<strong>({opt_key}) {esc(opt_text)}</strong>")
        else:
            s2_wrong_options.append({
                "tag": f"({opt_key})",
                "body": esc(opt_text) or "非本題正確選項。",
            })
    if not s2_green_bullets:
        s2_green_bullets.append(f"<strong>({ans}) 正確選項</strong>")

    # Stage 3
    s3_table = []
    for row in parsed.get("s3_rows", [])[:4]:
        if isinstance(row, (list, tuple)) and len(row) >= 3:
            s3_table.append({
                "opt": esc(row[0]),
                "pos": esc(row[1]),
                "key": esc(row[2]),
            })
    if not s3_table:
        for opt_key in ("A", "B", "C", "D"):
            s3_table.append({
                "opt": f"({opt_key})",
                "pos": "正解" if opt_key == ans else "干擾項",
                "key": esc(opts.get(opt_key, "")[:40]),
            })

    # Stage 4
    s4_bullets = [esc(b) for b in parsed.get("s4_bullets", [])[:4]]
    if not s4_bullets:
        s4_bullets = [esc(parsed.get("mnemonic") or "依題幹情境與關鍵字對應正確概念。")]
    s4_callout = esc(parsed.get("mnemonic") or f"官方答案對照：({ans})")

    # Stage 5
    s5_steps = []
    for st in parsed.get("s5_steps", [])[:4]:
        if isinstance(st, (list, tuple)) and len(st) >= 2:
            s5_steps.append({"title": esc(st[0]), "sub": esc(st[1])})
        elif isinstance(st, dict):
            s5_steps.append({"title": esc(st.get("title", "")), "sub": esc(st.get("sub", ""))})
    if not s5_steps:
        s5_steps = [
            {"title": "1. 辨識情境", "sub": esc(s1_pills[0])},
            {"title": "2. 對照選項", "sub": f"鎖定 ({ans})"},
            {"title": "3. 驗證答案", "sub": esc(parsed.get("difficulty") or "初級")},
        ]

    # Footer
    tags = [esc(t) for t in parsed.get("keywords", [])[:4]] or [esc(set_name)]
    sources = []
    for src in parsed.get("sources", [])[:3]:
        if isinstance(src, (list, tuple)) and len(src) >= 2:
            sources.append({"title": esc(src[0]), "desc": esc(src[1])})
        elif isinstance(src, dict):
            sources.append({"title": esc(src.get("title", "")), "desc": esc(src.get("desc", ""))})
    if not sources:
        sources = [{"title": "官方試題與公開技術文件", "desc": esc(set_name)}]

    return {
        "num": num_str,
        "answer": ans,
        "topic": esc(title),
        "banner_title": esc(title),
        "s1_sub": "核心情境與關鍵字",
        "s1_bullets": s1_bullets,
        "s1_pills": s1_pills,
        "s1_box_label": "題幹重點",
        "s1_box_body": esc(scenario),
        "s2_sub": "選項對比與錯因",
        "s2_correct_title": f"正解 ({ans})",
        "s2_green_bullets": s2_green_bullets,
        "s2_wrong_options": s2_wrong_options,
        "s2_rule": esc(parsed.get("mnemonic") or "依題幹情境與關鍵字排除干擾項。"),
        "s3_sub": "網路查證與四選項比較",
        "s3_table": s3_table,
        "s3_box_title": "查證重點",
        "s3_box_body": esc(parsed.get("mnemonic") or "對照公開技術文件與官方定義。"),
        "s4_sub": "考點與選答口訣",
        "s4_bullets": s4_bullets,
        "s4_callout": s4_callout,
        "s5_sub": "解題步驟與回饋迴路",
        "s5_steps": s5_steps,
        "s5_loop_label": esc(parsed.get("loop_text") or "情境 → 判斷 → 驗證"),
        "s5_loop_aria": esc(parsed.get("loop_text") or "情境 → 判斷 → 驗證"),
        "level_label": esc(parsed.get("difficulty") or "初級"),
        "level_reason": esc(parsed.get("scope_desc") or f"官方答案對照：({ans})"),
        "motive": esc(parsed.get("motive") or "測驗對核心概念與應用情境的理解。"),
        "tags": tags,
        "sources": sources,
    }


def main():
    _, pdf_map = load_questions_map()
    DOCS_DIAGRAMS_DIR.mkdir(parents=True, exist_ok=True)

    generated_count = 0
    preserved_count = 0
    index_entries = []

    for set_name in SET_NAMES:
        md_dir = Path(OPENCODE_MD_SRC) / set_name
        out_dir = ANTIGRAVITY_OUT / set_name
        out_dir.mkdir(parents=True, exist_ok=True)

        pdf_file = pdf_map.get(set_name)
        if not pdf_file:
            raise RuntimeError(f"Missing PDF mapping for {set_name}")

        for q_num in range(1, 51):
            num_str = f"{q_num:02d}"
            target_html = out_dir / f"({num_str}){set_name}.html"
            if target_html.exists():
                preserved_count += 1
            else:
                md_path = md_dir / f"({num_str}){set_name}.文字確認.md"
                if not md_path.exists():
                    raise FileNotFoundError(f"Missing OpenCode MD: {md_path}")
                parsed = parse_md(str(md_path))
                q_dict = build_q_dict(parsed, q_num, set_name)
                html_content = render_question_html(q_dict, subject_label=set_name)
                target_html.write_text(html_content, encoding="utf-8")
                generated_count += 1

            # Sync to docs/data/extracted/antigravity-diagrams/
            docs_html = DOCS_DIAGRAMS_DIR / f"({num_str}){set_name}.html"
            shutil.copy2(target_html, docs_html)
            index_entries.append((f"{pdf_file}#q{q_num}", f"data/extracted/antigravity-diagrams/({num_str}){set_name}.html"))

    # Write antigravity_diagram_index.js
    lines = [
        "(function () {",
        '  "use strict";',
        "",
        "  const diagrams = {",
    ]
    for key, val in index_entries:
        lines.append(f'    {json.dumps(key, ensure_ascii=False)}: {json.dumps(val, ensure_ascii=False)},')
    lines.extend([
        "  };",
        "",
        "  window.ANTIGRAVITY_DIAGRAMS = diagrams;",
        "})();",
        "",
    ])
    DOCS_INDEX_JS.write_text("\n".join(lines), encoding="utf-8")
    print(f"Done! Generated: {generated_count}, Preserved: {preserved_count}, Total indexed: {len(index_entries)}")


if __name__ == "__main__":
    main()
