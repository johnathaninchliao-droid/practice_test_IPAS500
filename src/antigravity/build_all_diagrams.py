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
    ans = parsed.get("official") or "A"
    stem_list = parsed.get("stem") or []
    scen_list = parsed.get("scen") or []
    kw_list = parsed.get("kw") or []

    title = (scen_list[0] if scen_list else (stem_list[0] if stem_list else f"第 {num_str} 題"))
    if len(title) > 36:
        title = title[:36] + "…"

    # Stage 1: 情境與關鍵字
    s1_bullets = [esc(x) for x in scen_list[:3]] or [esc(x) for x in stem_list[:2]] or [esc(title)]
    s1_pills = [esc(k) for k in kw_list[:6]] or [esc(set_name)]
    s1_box_body = esc(" ".join(stem_list)) if stem_list else esc(" ".join(scen_list))

    # Stage 2: 選項對比與錯因 (s2: [[opt, status, reason], ...])
    s2_green_bullets = []
    s2_wrong_options = []
    s2_list = parsed.get("s2") or []
    if s2_list:
        for row in s2_list:
            if len(row) >= 3:
                opt_k, status, body = row[0], row[1], row[2]
                if opt_k == ans or "正解" in status:
                    s2_green_bullets.append(f"<strong>({opt_k})</strong> {esc(body)}")
                else:
                    s2_wrong_options.append({
                        "tag": f"({opt_k}) {esc(status)}",
                        "body": esc(body),
                    })
    if not s2_green_bullets:
        s2_green_bullets.append(f"<strong>({ans}) 正確選項</strong>")

    rule_text = parsed.get("rule") or (parsed.get("rule_items") or [""])[0] or "依題幹情境與關鍵字排除干擾項。"

    # Stage 3 & 4: 網路查證與考點 (s4: [[claim, url, result], ...])
    s3_table = []
    s4_bullets = []
    for item in (parsed.get("s4") or [])[:4]:
        if isinstance(item, (list, tuple)) and len(item) >= 3:
            claim, url, res = item[0], item[1], item[2]
            s3_table.append({
                "opt": esc(claim[:24]),
                "pos": "已查證",
                "key": esc(res[:80] if res else url),
            })
            s4_bullets.append(f"<strong>{esc(claim)}</strong>：{esc(res or url)}")
    if not s3_table:
        for row in s2_list[:4]:
            if len(row) >= 3:
                s3_table.append({
                    "opt": f"({row[0]})",
                    "pos": esc(row[1]),
                    "key": esc(row[2][:60]),
                })
    if not s4_bullets:
        s4_bullets = [esc(x) for x in (parsed.get("s3") or [])[:3]] or [esc(rule_text)]

    # Stage 5: 解題步驟與回饋迴路 (infer: [[title, desc], ...])
    s5_steps = []
    for st in (parsed.get("infer") or [])[:4]:
        if isinstance(st, (list, tuple)) and len(st) >= 2:
            clean_desc = re.sub(r"https?://\S+", "", str(st[1])).strip()
            s5_steps.append({"title": esc(st[0]), "sub": esc(clean_desc[:60])})
    if not s5_steps:
        s5_steps = [
            {"title": "1. 辨識情境", "sub": esc(s1_pills[0])},
            {"title": "2. 對照選項", "sub": f"鎖定 ({ans})"},
            {"title": "3. 驗證答案", "sub": esc(parsed.get("level") or "初級")},
        ]

    # Footer
    tags = [esc(t) for t in kw_list[:4]] or [esc(set_name)]
    sources = []
    for src in (parsed.get("src") or [])[:3]:
        if isinstance(src, dict):
            s_title = src.get("claim") or src.get("title") or "公開技術文件"
            s_desc = src.get("result") or ", ".join(src.get("urls") or []) or set_name
            sources.append({"title": esc(s_title), "desc": esc(s_desc[:100])})
    if not sources:
        sources = [{"title": "官方試題與公開技術文件", "desc": esc(set_name)}]

    level_raw = (parsed.get("level") or "初級").strip("【】； ")
    reason_raw = parsed.get("reason") or f"官方答案對照：({ans})"
    motive_raw = parsed.get("motive") or "測驗對核心概念與應用情境的理解。"

    first_step_title = s5_steps[0]["title"] if s5_steps else "Step 1"
    last_step_title = s5_steps[-1]["title"] if s5_steps else "最後一步"
    loop_label = f"反饋迴路：{last_step_title} → {first_step_title}"
    if len(loop_label) > 28:
        loop_label = f"{last_step_title[:10]} → {first_step_title[:10]}"
    loop_aria = f"動態反饋迴路：起點為「{last_step_title}」，終點回饋至「{first_step_title}」"

    return {
        "num": num_str,
        "answer": ans,
        "topic": esc(title),
        "banner_title": esc(title),
        "s1_sub": "核心情境與關鍵字",
        "s1_bullets": s1_bullets,
        "s1_pills": s1_pills,
        "s1_box_label": "題幹重點",
        "s1_box_body": s1_box_body,
        "s2_sub": "選項對比與錯因",
        "s2_correct_title": f"正解 ({ans})",
        "s2_green_bullets": s2_green_bullets,
        "s2_wrong_options": s2_wrong_options,
        "s2_rule": esc(rule_text),
        "s3_sub": "網路查證與四選項比較",
        "s3_table": s3_table,
        "s3_box_title": "選答規則",
        "s3_box_body": esc(rule_text),
        "s4_sub": "考點與查證結論",
        "s4_bullets": s4_bullets,
        "s4_callout": esc(rule_text),
        "s5_sub": "解題步驟與回饋迴路",
        "s5_steps": s5_steps,
        "s5_loop_label": loop_label,
        "s5_loop_aria": loop_aria,
        "level_label": esc(level_raw),
        "level_reason": esc(reason_raw),
        "motive": esc(motive_raw),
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
            # Preserve 115.4-1.第二科 (01)-(20) & 115.4-2.第二科 (01) hand-crafted originals
            is_handcrafted = (set_name == "115.4-1.第二科" and q_num <= 20) or (set_name == "115.4-2.第二科" and q_num == 1)
            if target_html.exists() and is_handcrafted:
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
