# -*- coding: utf-8 -*-
"""Batch-generate all 500 Antigravity v2 solve-first interactive HTML pages,
preserving the 5 hand-crafted v2 pilots (01, 04, 09, 11, 24),
syncing to docs/data/extracted/antigravity-diagrams/ and updating antigravity_diagram_index.js.
"""

import html
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from antigravity.build_pilot_01_11 import build_all5, verify_v2
from antigravity.v2_interactive_renderer import render_v2_html
from build_opencode_diagrams import (
    EXTRACTED,
    SRC as OPENCODE_MD_SRC,
    normalize_traditional,
    option_letters,
    parse_md,
    strip_md,
)

QUESTIONS_JS = ROOT / "docs" / "data" / "extracted" / "questions.js"
OUT_DIR = Path(EXTRACTED) / "詳解.圖解(antigravity)互動版"
DOCS_DIAGRAMS_DIR = ROOT / "docs" / "data" / "extracted" / "antigravity-diagrams"
DOCS_INDEX_JS = ROOT / "docs" / "data" / "extracted" / "antigravity_diagram_index.js"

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


def load_questions():
    txt = QUESTIONS_JS.read_text(encoding="utf-8")
    m = re.search(r"window\.QUESTION_BANK\s*=\s*(\{[\s\S]*\})\s*;?\s*$", txt)
    bank = json.loads(m.group(1))["questions"]
    by_id = {q["id"]: q for q in bank}
    pdf_map = {}
    for q in bank:
        sf = q.get("source_file", "")
        ym = re.search(r"(\d{3})年第(\d-\d)次.*_(第一科|第二科)_", sf)
        if ym:
            pdf_map[f"{ym.group(1)}.{ym.group(2)}.{ym.group(3)}"] = sf
    return bank, by_id, pdf_map


def classify_question(q_text: str, choices: dict) -> str:
    """Classify strictly in Antigravity共同規則.pdf priority order:
    計算題 -> 法規／倫理 -> 參數／程度 -> 判斷／流程 -> 定義／對照
    """
    full = q_text + " " + " ".join(choices.values())
    if re.search(r"混淆矩陣|F1|精確率|召回率|準確率.*\d|TP|FP|FN|TN|計算|公式|%\s*[，。]", full):
        return "calc_steps"
    if re.search(r"個資法|個人資料保護法|歐盟|AI\s*法案|基本法|法規|倫理|隱私|版權|著作權|風險分級|透明度|合規|公平性|問責", full):
        return "law_card"
    if re.search(r"學習率|閾值|門檻|temperature|溫度參數|Human-over-the-loop|介入程度|權重|比例|參數", full, re.I):
        return "slider"
    if re.search(r"最適合|應該選擇|哪一種方法|步驟|流程|順序|優先|如何處理|遇到.*時", full):
        return "decision_tree"
    return "compare_table"


def clean(text: str) -> str:
    return normalize_traditional(re.sub(r"\s+", " ", strip_md(str(text or ""))).strip())


def build_svg_for_type(q_type: str, q: dict, kw_pills: list) -> str:
    subj = html.escape(q["subject_label"])
    num = q["number"]
    k1 = html.escape(kw_pills[0] if len(kw_pills) > 0 else "核心概念")
    k2 = html.escape(kw_pills[1] if len(kw_pills) > 1 else "情境條件")
    k3 = html.escape(kw_pills[2] if len(kw_pills) > 2 else "考場判準")
    ans = html.escape(q["answer"])
    ans_txt = html.escape(clean(q["choices"][q["answer"]])[:24])

    if q_type == "decision_tree":
        return (
            f'<svg viewBox="0 0 760 175" role="img" aria-label="第 {num} 題實景流程示意圖">'
            '<rect x="8" y="8" width="744" height="159" rx="12" fill="#0b1324" stroke="#1e293b"/>'
            '<rect x="26" y="42" width="200" height="88" rx="10" fill="#1e3a8a" stroke="#3b82f6" stroke-width="2"/>'
            f'<text x="126" y="76" fill="#fff" font-size="14" font-weight="800" text-anchor="middle">題幹情境輸入</text>'
            f'<text x="126" y="102" fill="#bfdbfe" font-size="12.5" text-anchor="middle">{k1}／{k2}</text>'
            '<line x1="226" y1="86" x2="278" y2="86" stroke="#22c55e" stroke-width="3"/>'
            '<rect x="278" y="42" width="200" height="88" rx="10" fill="#2e1065" stroke="#a855f7" stroke-width="2"/>'
            '<text x="378" y="76" fill="#d8b4fe" font-size="14" font-weight="800" text-anchor="middle">兩步刪去判斷</text>'
            f'<text x="378" y="102" fill="#e9d5ff" font-size="12.5" text-anchor="middle">依 {k3} 排除干擾</text>'
            '<line x1="478" y1="86" x2="530" y2="86" stroke="#22c55e" stroke-width="3"/>'
            '<rect x="530" y="42" width="204" height="88" rx="10" fill="#052e16" stroke="#22c55e" stroke-width="2.5"/>'
            f'<text x="632" y="74" fill="#86efac" font-size="14" font-weight="800" text-anchor="middle">鎖定正解 ({ans})</text>'
            f'<text x="632" y="102" fill="#dcfce7" font-size="12" text-anchor="middle">{ans_txt}</text>'
            "</svg>"
        )
    if q_type == "law_card":
        return (
            f'<svg viewBox="0 0 760 165" role="img" aria-label="第 {num} 題法規治理實景示意圖">'
            '<rect x="8" y="8" width="744" height="149" rx="12" fill="#0b1324" stroke="#1e293b"/>'
            '<rect x="26" y="34" width="220" height="96" rx="10" fill="#1e3a8a" stroke="#3b82f6" stroke-width="2"/>'
            f'<text x="136" y="68" fill="#fff" font-size="14" font-weight="800" text-anchor="middle">{subj} 合規情境</text>'
            f'<text x="136" y="96" fill="#fde68a" font-size="12.5" text-anchor="middle">{k1}・{k2}</text>'
            '<line x1="246" y1="82" x2="306" y2="82" stroke="#22c55e" stroke-width="3"/>'
            '<rect x="306" y="28" width="426" height="108" rx="10" fill="#052e16" stroke="#22c55e" stroke-width="2.5"/>'
            f'<text x="519" y="62" fill="#86efac" font-size="15" font-weight="800" text-anchor="middle">法規／倫理要件對應 → ({ans})</text>'
            f'<text x="519" y="92" fill="#dcfce7" font-size="13" text-anchor="middle">{ans_txt}</text>'
            f'<text x="519" y="116" fill="#fde68a" font-size="12" text-anchor="middle">考場判準：{k3}</text>'
            "</svg>"
        )
    return (
        f'<svg viewBox="0 0 760 165" role="img" aria-label="第 {num} 題概念對照實景示意圖">'
        '<rect x="8" y="8" width="744" height="149" rx="12" fill="#0b1324" stroke="#1e293b"/>'
        '<rect x="28" y="32" width="330" height="100" rx="10" fill="#052e16" stroke="#22c55e" stroke-width="2.5"/>'
        f'<text x="193" y="64" fill="#86efac" font-size="14.5" font-weight="800" text-anchor="middle">符合題幹條件 ({ans})</text>'
        f'<text x="193" y="92" fill="#dcfce7" font-size="12.5" text-anchor="middle">{ans_txt}</text>'
        f'<text x="193" y="116" fill="#fde68a" font-size="12" text-anchor="middle">關鍵字：{k1}</text>'
        '<rect x="398" y="32" width="334" height="100" rx="10" fill="#450a0a" stroke="#ef4444" stroke-width="2"/>'
        '<text x="565" y="64" fill="#fca5a5" font-size="14.5" font-weight="800" text-anchor="middle">常見混淆干擾項（其餘選項）</text>'
        f'<text x="565" y="92" fill="#fee2e2" font-size="12.5" text-anchor="middle">概念錯置或缺少 {k2}</text>'
        f'<text x="565" y="116" fill="#cbd5e1" font-size="12" text-anchor="middle">用「{k3}」30 秒區隔</text>'
        "</svg>"
    )


def build_item_from_md(q: dict, parsed: dict, set_name: str) -> dict:
    ans = q["answer"]
    choices = q["choices"]
    q_type = classify_question(q["question"], choices)
    s2_rows = parsed.get("s2") or []

    # Map each option letter -> verified reason from OpenCode Markdown
    opt_reason = {}
    for row in s2_rows:
        if len(row) >= 4:
            for ltr in option_letters(row[0]):
                opt_reason[ltr] = clean(row[3])
        elif len(row) >= 3:
            for ltr in option_letters(row[0]):
                opt_reason[ltr] = clean(row[2])

    diagnostics = {}
    elimination_order = []
    for ltr in ["A", "B", "C", "D"]:
        if ltr == ans:
            continue
        reason = opt_reason.get(ltr) or f"選項 ({ltr}) 與題幹要求的核心條件不相符，屬於干擾敘述。"
        choice_snippet = clean(choices.get(ltr, ""))[:18] or f"選項 ({ltr})"
        diagnostics[ltr] = f"你會選 ({ltr}) 通常是看到「{choice_snippet}…」，但請注意：{reason}"
        elimination_order.append({
            "opt": ltr,
            "keyword": choice_snippet,
            "reason": reason,
        })

    correct_why = opt_reason.get(ans) or f"選項 ({ans}) 精準符合題幹條件與核心概念。"
    kw_pills = [clean(k).strip("# ") for k in (parsed.get("kw") or []) if clean(k).strip("# ")][:4]
    if not kw_pills:
        kw_pills = [set_name, f"正解 ({ans})"]

    s4_list = [clean(x) for x in (parsed.get("s4") or []) if clean(x)]
    mnemonic = s4_list[0][:65] if s4_list else f"鎖定「{kw_pills[0]}」，排除不相干干擾項即得 ({ans})。"
    mnemonic = mnemonic.lstrip("口訣：:")

    # Build a grounded reverse/variant question from the question's own choices
    wrong_letters = [l for l in ["A", "B", "C", "D"] if l != ans]
    target_wrong = wrong_letters[0]
    var_choices = {k: clean(v) for k, v in choices.items()}
    var_diag = {}
    for ltr in ["A", "B", "C", "D"]:
        if ltr == target_wrong:
            continue
        if ltr == ans:
            var_diag[ltr] = f"選項 ({ltr}) 是原題的「正確敘述／正解」，但這題變形題問的是『不符合／錯誤』的那一項！"
        else:
            var_diag[ltr] = f"雖然 ({ltr}) 也不符合原題，但請對照題目指定的條件再選一次。"

    variant_q = {
        "question": f"【變形實戰｜反向檢核】針對同一情境：「{clean(q['question'])[:75]}…」若要找出「不符合該題要求（屬於常見干擾錯項）」的敘述，下列哪一項最明顯應優先刪除？",
        "choices": var_choices,
        "answer": target_wrong,
        "diagnostics": var_diag,
        "correct_why": f"沒錯！選項 ({target_wrong}) 因為「{opt_reason.get(target_wrong, '與題幹核心條件不符')}」，在考場上應優先刪除！",
    }

    # Concept sources from parsed md URLs
    src_urls = []
    for row in (parsed.get("src") or []):
        for cell in row:
            for u in re.findall(r"https?://[^\s\)\]>\"']+", str(cell)):
                if u not in src_urls:
                    src_urls.append(u)
    concept_sources = [{"name": u, "url": u} for u in src_urls[:3]]

    svg_html = build_svg_for_type(q_type, q, kw_pills)

    # Module spec per type
    if q_type == "slider":
        module = {
            "title": "拖動「關鍵參數／程度」滑桿，即時觀察實景判斷變化",
            "param_label": "情境嚴格度／介入程度",
            "zones": [
                {"min": 0, "max": 33, "mode": "out", "name": "低區間（0–33%）", "scene": f"保守／低度條件下，易落入 ({wrong_letters[0]}) 或 ({wrong_letters[1]}) 的極端情境。", "exam_phrase": clean(choices[wrong_letters[0]])[:45]},
                {"min": 34, "max": 66, "mode": "over", "name": "核心平衡區間（34–66%）", "scene": f"對齊題幹核心條件：{correct_why[:55]}", "exam_phrase": clean(choices[ans])[:45]},
                {"min": 67, "max": 100, "mode": "in", "name": "高區間（67–100%）", "scene": f"過度嚴格／高度介入條件，通常對應 ({wrong_letters[2]}) 等限制條件。", "exam_phrase": clean(choices[wrong_letters[2]])[:45]},
            ],
        }
    elif q_type == "decision_tree":
        module = {
            "title": "自己點選樹狀分支（無劇透），完成後解鎖實景流程圖",
            "start": "n1",
            "post_scene_svg": svg_html,
            "nodes": {
                "n1": {
                    "type": "question",
                    "q": f"Step 1：先確認題幹的核心條件「{kw_pills[0]}」，是否已經排除明顯相反的干擾項 ({wrong_letters[0]})？",
                    "yes_label": "是，已排除明顯干擾",
                    "no_label": "還沒，先看所有選項",
                    "yes": "n2",
                    "no": "leaf_n1_no",
                },
                "leaf_n1_no": {
                    "type": "leaf",
                    "is_correct": False,
                    "title": "考場時間有限，建議先抓關鍵字刪除！",
                    "desc": f"看到「{clean(choices[wrong_letters[0]])[:22]}」即可先刪 ({wrong_letters[0]})：{opt_reason.get(wrong_letters[0], '')}",
                },
                "n2": {
                    "type": "question",
                    "q": f"Step 2：剩下選項中，哪一項完整滿足「{clean(choices[ans])[:26]}…」？",
                    "yes_label": f"鎖定選項 ({ans})",
                    "no_label": f"選其他選項 ({wrong_letters[1]} / {wrong_letters[2]})",
                    "yes": "leaf_ok",
                    "no": "leaf_wrong",
                },
                "leaf_wrong": {
                    "type": "leaf",
                    "is_correct": False,
                    "title": "踩到剩餘干擾項陷阱",
                    "desc": f"({wrong_letters[1]}) {opt_reason.get(wrong_letters[1], '')}；({wrong_letters[2]}) {opt_reason.get(wrong_letters[2], '')}",
                },
                "leaf_ok": {
                    "type": "leaf",
                    "is_correct": True,
                    "title": f"判斷正確！鎖定正解 ({ans})",
                    "desc": correct_why,
                },
            },
        }
    elif q_type == "law_card":
        mappings = []
        for ltr in ["A", "B", "C", "D"]:
            mappings.append({
                "law_name": f"選項 ({ltr})",
                "article": "符合題幹要件" if ltr == ans else "干擾／不符合要件",
                "gist": clean(choices[ltr])[:48],
                "match": f"({ltr}) {'本題正解！' + correct_why[:38] if ltr == ans else opt_reason.get(ltr, '與題幹條件不符，刪。')[:42]}",
                "is_target": ltr == ans,
            })
        module = {
            "title": "實景情境＋四選項法規／治理要件對應",
            "scene_svg": svg_html,
            "scenario_summary": clean(q["question"]),
            "key_facts": kw_pills[:3],
            "mappings": mappings,
        }
    elif q_type == "calc_steps":
        module = {
            "title": "公式推演＋門檻即時人數變化模擬",
            "formulas": [
                {"name": "核心指標判準", "expr": f"{kw_pills[0]} ↔ {kw_pills[1] if len(kw_pills)>1 else '權衡取捨'}"},
                {"name": "正解結論", "expr": f"({ans}) {clean(choices[ans])[:32]}"},
            ],
            "steps": [
                {"title": "抓出題幹條件與目標", "math": clean(q["question"])[:65], "note": f"關鍵線索：{' / '.join(kw_pills)}"},
                {"title": "排除反向或無關選項", "math": f"刪除 ({wrong_letters[0]})、({wrong_letters[1]})、({wrong_letters[2]})", "note": correct_why},
            ],
            "threshold_sim": True,
        }
    else:  # compare_table
        rows = []
        for ltr in ["A", "B", "C", "D"]:
            is_ok = ltr == ans
            rows.append({
                "name": f"選項 ({ltr})",
                "tag": "本題正解" if is_ok else "干擾錯項",
                "definition": clean(choices[ltr])[:46],
                "key_diff": "精準符合題幹條件" if is_ok else (opt_reason.get(ltr, "概念錯置")[:46]),
                "scenario": kw_pills[0],
                "exam_rule": "保留選用" if is_ok else "看到關鍵差異即刪",
                "is_target": is_ok,
            })
        module = {
            "title": "四選項實景與關鍵差異並排對照",
            "scene_svg": svg_html,
            "rows": rows,
        }

    return {
        "id": q["id"],
        "filename": f"({q['number']:02d}){set_name}.html",
        "set_label": set_name,
        "number": q["number"],
        "question": q["question"],
        "choices": choices,
        "answer": ans,
        "q_type": q_type,
        "diagnostics": diagnostics,
        "elimination_order": elimination_order,
        "correct_why": correct_why,
        "correct_keywords": kw_pills,
        "mnemonic": mnemonic,
        "variant_question": variant_q,
        "alt_answer": None,
        "concept_sources": concept_sources,
        "source_citation": (
            f"{q['year']} 年第 {q['session']} 次初級 AI 應用規劃師 {q['subject_label']} 第 {q['number']} 題，"
            f"原始試題 PDF：{q['source_file']}，第 {q['source_page']} 頁。"
        ),
        "module": module,
    }


def main():
    bank, by_id, pdf_map = load_questions()
    pilots = {p["id"]: p for p in build_all5(by_id)}

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    DOCS_DIAGRAMS_DIR.mkdir(parents=True, exist_ok=True)

    index_map = {}
    type_counts = {}
    errors = []

    for set_name in SET_NAMES:
        sf = pdf_map[set_name]
        md_dir = Path(OPENCODE_MD_SRC) / set_name
        for q_num in range(1, 51):
            qid = f"{sf}#q{q_num}"
            q = by_id[qid]
            fname = f"({q_num:02d}){set_name}.html"

            if qid in pilots:
                item = pilots[qid]
            else:
                md_files = list(md_dir.glob(f"({q_num:02d})*.md"))
                parsed = parse_md(md_files[0]) if md_files else {}
                item = build_item_from_md(q, parsed, set_name)

            type_counts[item["q_type"]] = type_counts.get(item["q_type"], 0) + 1
            html_str = render_v2_html(item)

            out_path = OUT_DIR / fname
            docs_path = DOCS_DIAGRAMS_DIR / fname
            out_path.write_text(html_str, encoding="utf-8")
            docs_path.write_text(html_str, encoding="utf-8")

            errs = verify_v2(docs_path, item)
            if errs:
                errors.append((fname, errs))

            index_map[qid] = f"data/extracted/antigravity-diagrams/{fname}"

    index_js = "window.ANTIGRAVITY_DIAGRAMS = " + json.dumps(index_map, ensure_ascii=False, indent=2) + ";\n"
    DOCS_INDEX_JS.write_text(index_js, encoding="utf-8")

    print(f"Generated & synced: {len(index_map)} / 500 pages")
    print("Type distribution:", type_counts)
    print("Verification errors:", len(errors))
    if errors:
        for fn, er in errors[:10]:
            print("  FAIL:", fn, er)
        sys.exit(1)


if __name__ == "__main__":
    main()
