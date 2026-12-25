# -*- coding: utf-8 -*-
"""Build and verify all 5 v2 solve-first interactive pilot pages (01, 04, 09, 11, 24)."""

import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from antigravity.v2_interactive_renderer import render_v2_html

QUESTIONS_JS = ROOT / "docs" / "data" / "extracted" / "questions.js"
OUT_DIR = ROOT / "data" / "extracted(各代理生成區allow)" / "詳解.圖解(antigravity)互動版_試作"
DESKTOP_DIR = Path.home() / "Desktop" / "antugravity"


def load_bank():
    txt = QUESTIONS_JS.read_text(encoding="utf-8")
    m = re.search(r"window\.QUESTION_BANK\s*=\s*(\{[\s\S]*\})\s*;?\s*$", txt)
    data = json.loads(m.group(1))
    return {q["id"]: q for q in data["questions"]}


def build_all5(bank: dict):
    q1_id = "114年第4-4次初級AI應用規劃師_第一科_人工智慧基礎概論(當次試題公告114_20251226000442.pdf#q1"
    q4_id = "114年第4-4次初級AI應用規劃師_第一科_人工智慧基礎概論(當次試題公告114_20251226000442.pdf#q4"
    q9_id = "114年第4-4次初級AI應用規劃師_第一科_人工智慧基礎概論(當次試題公告114_20251226000442.pdf#q9"
    q11_id = "114年第4-4次初級AI應用規劃師_第一科_人工智慧基礎概論(當次試題公告114_20251226000442.pdf#q11"
    q24_id = "115年第4-3次初級AI應用規劃師_第一科_人工智慧基礎概論_公告試題_20260906220418.pdf#q24"

    clustering_scene_svg = """
    <svg viewBox="0 0 760 210" role="img" aria-label="用戶分群實景示意圖：無標籤行為分群">
      <rect x="8" y="8" width="744" height="194" rx="12" fill="#0b1324" stroke="#1e293b"/>
      <text x="150" y="34" fill="#94a3b8" font-size="13.5" font-weight="700" text-anchor="middle">1. 原始用戶行為（無任何分類標籤）</text>
      <rect x="30" y="46" width="240" height="136" rx="10" fill="#0f172a" stroke="#334155"/>
      <circle cx="80" cy="85" r="7" fill="#cbd5e1"/><circle cx="100" cy="95" r="7" fill="#cbd5e1"/><circle cx="72" cy="110" r="7" fill="#cbd5e1"/>
      <circle cx="185" cy="80" r="7" fill="#cbd5e1"/><circle cx="208" cy="92" r="7" fill="#cbd5e1"/><circle cx="195" cy="108" r="7" fill="#cbd5e1"/>
      <circle cx="130" cy="145" r="7" fill="#cbd5e1"/><circle cx="155" cy="155" r="7" fill="#cbd5e1"/><circle cx="145" cy="130" r="7" fill="#cbd5e1"/>
      <text x="150" y="174" fill="#64748b" font-size="12" text-anchor="middle">瀏覽頻率・客單價・停留秒數</text>

      <line x1="278" y1="114" x2="328" y2="114" stroke="#22c55e" stroke-width="3"/>
      <polygon points="328,108 340,114 328,120" fill="#22c55e"/>
      <text x="308" y="102" fill="#86efac" font-size="12" font-weight="700" text-anchor="middle">自動分群</text>

      <text x="535" y="34" fill="#86efac" font-size="13.5" font-weight="800" text-anchor="middle">2. 依行為聚成 3 群 → 精準行銷策略</text>
      <rect x="348" y="46" width="384" height="136" rx="10" fill="#052e16" stroke="#22c55e" stroke-width="2"/>
      <rect x="364" y="58" width="110" height="112" rx="8" fill="#0f172a" stroke="#38bdf8"/>
      <text x="419" y="80" fill="#38bdf8" font-size="13" font-weight="800" text-anchor="middle">A 群：高頻 VIP</text>
      <circle cx="404" cy="105" r="6" fill="#38bdf8"/><circle cx="424" cy="112" r="6" fill="#38bdf8"/><circle cx="412" cy="124" r="6" fill="#38bdf8"/>
      <text x="419" y="155" fill="#bae6fd" font-size="11.5" text-anchor="middle">推新品／會員禮</text>

      <rect x="485" y="58" width="110" height="112" rx="8" fill="#0f172a" stroke="#fbbf24"/>
      <text x="540" y="80" fill="#fbbf24" font-size="13" font-weight="800" text-anchor="middle">B 群：比價敏感</text>
      <circle cx="525" cy="108" r="6" fill="#fbbf24"/><circle cx="548" cy="102" r="6" fill="#fbbf24"/><circle cx="538" cy="122" r="6" fill="#fbbf24"/>
      <text x="540" y="155" fill="#fde68a" font-size="11.5" text-anchor="middle">推免運／折價券</text>

      <rect x="606" y="58" width="110" height="112" rx="8" fill="#0f172a" stroke="#f87171"/>
      <text x="661" y="80" fill="#f87171" font-size="13" font-weight="800" text-anchor="middle">C 群：流失預警</text>
      <circle cx="648" cy="110" r="6" fill="#f87171"/><circle cx="668" cy="118" r="6" fill="#f87171"/><circle cx="660" cy="98" r="6" fill="#f87171"/>
      <text x="661" y="155" fill="#fecaca" font-size="11.5" text-anchor="middle">發喚醒推播通知</text>
    </svg>"""

    l1_l2_svg = """
    <svg viewBox="0 0 760 185" role="img" aria-label="L1與L2正則化對特徵權重的實際影響示意圖">
      <rect x="8" y="8" width="744" height="169" rx="12" fill="#0b1324" stroke="#1e293b"/>
      <rect x="26" y="24" width="340" height="136" rx="10" fill="#052e16" stroke="#22c55e" stroke-width="2"/>
      <text x="196" y="48" fill="#86efac" font-size="14.5" font-weight="800" text-anchor="middle">L1（Lasso）：懲罰絕對值 λΣ|w|</text>
      <text x="48" y="78" fill="#e2e8f0" font-size="12.5">重要特徵 w₁</text><rect x="145" y="66" width="180" height="14" rx="4" fill="#22c55e"/>
      <text x="48" y="106" fill="#94a3b8" font-size="12.5">雜訊特徵 w₂</text><rect x="145" y="94" width="4" height="14" rx="2" fill="#ef4444"/><text x="160" y="106" fill="#fca5a5" font-size="12" font-weight="700">直接歸零 = 0（自動剔除）</text>
      <text x="48" y="134" fill="#94a3b8" font-size="12.5">雜訊特徵 w₃</text><rect x="145" y="122" width="4" height="14" rx="2" fill="#ef4444"/><text x="160" y="134" fill="#fca5a5" font-size="12" font-weight="700">直接歸零 = 0（稀疏解）</text>

      <rect x="394" y="24" width="340" height="136" rx="10" fill="#172554" stroke="#3b82f6" stroke-width="2"/>
      <text x="564" y="48" fill="#93c5fd" font-size="14.5" font-weight="800" text-anchor="middle">L2（Ridge）：懲罰平方 λΣw²</text>
      <text x="416" y="78" fill="#e2e8f0" font-size="12.5">重要特徵 w₁</text><rect x="513" y="66" width="130" height="14" rx="4" fill="#3b82f6"/>
      <text x="416" y="106" fill="#e2e8f0" font-size="12.5">次要特徵 w₂</text><rect x="513" y="94" width="36" height="14" rx="4" fill="#60a5fa"/><text x="558" y="106" fill="#bfdbfe" font-size="12">縮小但不為 0</text>
      <text x="416" y="134" fill="#e2e8f0" font-size="12.5">次要特徵 w₃</text><rect x="513" y="122" width="28" height="14" rx="4" fill="#60a5fa"/><text x="550" y="134" fill="#bfdbfe" font-size="12">全部權重平滑保留</text>
    </svg>"""

    sandbox_svg = """
    <svg viewBox="0 0 760 180" role="img" aria-label="AI監理沙盒（創新實驗環境）運作示意圖">
      <rect x="8" y="8" width="744" height="164" rx="12" fill="#0b1324" stroke="#1e293b"/>
      <rect x="24" y="42" width="165" height="96" rx="10" fill="#1e3a8a" stroke="#3b82f6" stroke-width="2"/>
      <text x="106" y="76" fill="#fff" font-size="14" font-weight="800" text-anchor="middle">新創／醫療 AI</text>
      <text x="106" y="98" fill="#bfdbfe" font-size="12" text-anchor="middle">想測試高創新應用</text>
      <text x="106" y="116" fill="#fde68a" font-size="12" text-anchor="middle">但怕觸犯現行法規</text>

      <line x1="189" y1="90" x2="235" y2="90" stroke="#22c55e" stroke-width="3"/>
      <rect x="235" y="26" width="290" height="128" rx="12" fill="#052e16" stroke="#22c55e" stroke-width="2.5" stroke-dasharray="6,3"/>
      <text x="380" y="54" fill="#86efac" font-size="15" font-weight="900" text-anchor="middle">監理沙盒 Regulatory Sandbox</text>
      <text x="380" y="78" fill="#dcfce7" font-size="12.5" text-anchor="middle">（台灣：創新實驗環境 ↔ 歐盟 AI Act §57）</text>
      <text x="380" y="104" fill="#fde68a" font-size="12.5" text-anchor="middle">✓ 限定期間與對象　✓ 主管機關監督</text>
      <text x="380" y="126" fill="#fde68a" font-size="12.5" text-anchor="middle">✓ 暫免部分法規罰則　✓ 保護個資安全</text>

      <line x1="525" y1="90" x2="570" y2="90" stroke="#22c55e" stroke-width="3"/>
      <rect x="570" y="42" width="166" height="96" rx="10" fill="#0f172a" stroke="#06b6d4" stroke-width="2"/>
      <text x="653" y="76" fill="#67e8f9" font-size="14" font-weight="800" text-anchor="middle">驗證通過後</text>
      <text x="653" y="98" fill="#e2e8f0" font-size="12" text-anchor="middle">正式落地商轉</text>
      <text x="653" y="116" fill="#94a3b8" font-size="12" text-anchor="middle">回饋修法依據</text>
    </svg>"""

    items = [
        # 01
        {
            "id": q1_id,
            "filename": "(01)114.4-4.第一科.html",
            "set_label": "114.4-4.第一科",
            "q_type": "slider",
            "diagnostics": {
                "A": "你會選 (A) 通常是看到「人類主動下達命令」，誤以為發號施令就是「在上方監督」。但只要 AI 必須等人類下令才能動，代表人類卡在決策流程裡面（迴圈內），不是「迴圈上」。",
                "C": "你會選 (C) 通常是把「在上方看著」和「平常不管、出事才接手」混在一起。C 強調「平時不參與」，在考題三層分類中屬於迴圈外（out-of-the-loop）。",
                "D": "你會選 (D) 通常是看到「審核與批准」，但 D 寫了「執行前、皆須逐一審核」，這是最嚴格的迴圈內（in-the-loop），不是自主運行＋可介入的迴圈上。",
            },
            "elimination_order": [
                {"opt": "D", "keyword": "執行前、皆須逐一審核與批准", "reason": "最明顯的 Human-in-the-loop（迴圈內），AI 沒蓋章就不能動，5 秒內先刪。"},
                {"opt": "A", "keyword": "只能提供建議、需主動下達命令", "reason": "主導權全在人類每次下令，同樣是卡在執行迴圈內，第二個刪。"},
                {"opt": "C", "keyword": "平時不參與、僅異常才接手", "reason": "沒有「日常監督」，屬於迴圈外（out-of-the-loop），最後刪掉。"},
            ],
            "correct_why": "看到「日常監督」＋「必要時可立即介入修正」，代表 AI 可自主運行、人類在上方盯著隨時踩煞車，完全符合本題的人在迴圈上（Human-over-the-loop）。",
            "correct_keywords": ["日常監督", "必要時可立即介入", "AI 自主運行"],
            "mnemonic": "over 頭上盯（日常監督可介入）、in 圈裡卡（每步必審）、out 圈外站（平時不管）。",
            "variant_question": {
                "question": "【變形實戰】某醫院導入 AI 影像輔助系統：每張 X 光片 AI 判讀後「必須由放射科醫師逐一簽核」才可發出報告。此流程最符合下列何種機制？",
                "choices": {
                    "A": "Human-in-the-loop（人在迴圈內）",
                    "B": "Human-over-the-loop（人在迴圈上）",
                    "C": "Human-out-of-the-loop（人在迴圈外）",
                    "D": "Unsupervised-loop（非監督迴圈）",
                },
                "answer": "A",
                "diagnostics": {
                    "B": "over-the-loop 是「日常監督、必要時才介入」，這裡寫「必須逐一簽核才可發出」，人類是必要關卡！",
                    "C": "out-of-the-loop 是平時不參與，跟「逐一簽核」完全相反。",
                    "D": "沒有 Unsupervised-loop 這種人類監督分級術語，屬於干擾選項。",
                },
                "correct_why": "抓到關鍵字「必須逐一簽核才可發出」＝執行前每步必審 → 鎖定 Human-in-the-loop (A)！",
            },
            "alt_answer": {
                "web_claim": "主流三層文獻（如 Pega）將「自主運作＋人類日常監督可介入」稱為 Human-on-the-loop；四層分類中 over-the-loop 多指更高層次的多系統／政策治理。",
                "diff": "本題未列 on-the-loop 選項，將「日常監督＋可立即介入」歸於 Human-over-the-loop（選項 B），而把「僅異常接手」區隔為選項 C。",
                "advice": "考場作答依官方標準選 (B)。切勿因英文文獻術語細分而改選 C 或 D。",
                "dispute_level": "中（術語分層差異）",
                "sources": [
                    {"kind": "原廠文件", "title": "Pega Academy - Human Oversight Patterns", "url": "https://academy.pega.com/topic/human-oversight-patterns-agentic-ai-solutions/v1/in/110586"},
                    {"kind": "歐盟法規", "title": "EU AI Act Article 14: Human Oversight", "url": "https://artificialintelligenceact.eu/article/14/"},
                ],
            },
            "concept_sources": [
                {"name": "Wikipedia: Human-in-the-loop", "url": "https://en.wikipedia.org/wiki/Human-in-the-loop"},
                {"name": "EU AI Act Article 14 (Human Oversight)", "url": "https://artificialintelligenceact.eu/article/14/"},
            ],
            "module": {
                "title": "拖動「人類介入程度」滑桿，即時看系統數字與角色位置變化",
                "param_label": "人類介入決策程度",
                "zones": [
                    {"min": 0, "max": 33, "mode": "out", "name": "區間 0–33%：人在迴圈外（Human-out-of-the-loop）", "scene": "1,000 筆貸款全由 AI 自動核准撥款，行員平時完全不看儀表板，只有系統崩潰或客訴爆量時才緊急接手。", "exam_phrase": "平時不參與、全自動、僅異常或重大錯誤才接手。"},
                    {"min": 34, "max": 66, "mode": "over", "name": "區間 34–66%：人在迴圈上（Human-over-the-loop）", "scene": "AI 自動跑核貸流程，行員在監控台進行日常監督與風險抽查，發現異常分數可立即按鍵介入修正或攔截。", "exam_phrase": "日常監督、自主運行＋必要時可立即介入修正或干預。"},
                    {"min": 67, "max": 100, "mode": "in", "name": "區間 67–100%：人在迴圈內（Human-in-the-loop）", "scene": "AI 算完建議額度後全部停住，每筆都必須等審核主管逐一簽核批准才能撥款，吞吐量大幅下降。", "exam_phrase": "執行前須逐一審核批准，或 AI 只給建議、人類下令才決策。"},
                ],
            },
        },
        # 04
        {
            "id": q4_id,
            "filename": "(04)114.4-4.第一科.html",
            "set_label": "114.4-4.第一科",
            "q_type": "compare_table",
            "diagnostics": {
                "A": "你會選 (A) 可能是誤以為「特徵／權重越多，模型資訊越豐富、正確率就越高」。但正則化的目的恰恰相反，是要「抑制過多無用權重」來防止過擬合！",
                "B": "你會選 (B) 是把 L1 和 L2 的英文別名記反了！Lasso 才是 L1（套索把沒用的權重套成 0）；L2 叫做 Ridge（脊迴歸）。",
                "D": "你會選 (D) 是把「歸零效果」記反了！L1 才會把無關特徵的權重直接壓成 0（做特徵選擇）；L2 只是讓權重平均變小，幾乎不會剛好變成 0。",
            },
            "elimination_order": [
                {"opt": "A", "keyword": "權重個數愈多，愈能提升正確率", "reason": "違背正則化「簡化模型、防過擬合」的基本常識，5 秒內先刪。"},
                {"opt": "B", "keyword": "L2 稱為 Lasso", "reason": "英文別名記反！L1 才是 Lasso、L2 是 Ridge，第二個秒刪。"},
                {"opt": "D", "keyword": "L2 較 L1 會將特徵權重趨近於零", "reason": "特性剛好顛倒：L1（絕對值尖角）才容易把權重壓成 0，最後刪 D。"},
            ],
            "correct_why": "L1 正則化透過懲罰權重的「絕對值總和（λΣ|w|）」來縮小權重並控制模型複雜度，敘述完全正確。",
            "correct_keywords": ["L1 = 絕對值", "Lasso", "控制模型複雜度"],
            "mnemonic": "L1 絕對值像利刃（Lasso 砍成零）；L2 平方像山脊（Ridge 壓小不歸零）。",
            "variant_question": {
                "question": "【變形實戰】某金融模型有 200 個特徵，團隊懷疑其中 150 個是無關雜訊，希望訓練時「自動將無關特徵的權重壓成 0」以達成特徵選擇，應優先使用哪種正則化？",
                "choices": {
                    "A": "L2 正則化（Ridge）",
                    "B": "L1 正則化（Lasso）",
                    "C": "增加訓練樣本權重個數",
                    "D": "關閉正則化（λ = 0）",
                },
                "answer": "B",
                "diagnostics": {
                    "A": "Ridge（L2）會保留所有特徵並把權重平均壓小，不會把無關特徵壓成 0。",
                    "C": "增加無關權重只會讓過擬合更嚴重。",
                    "D": "λ = 0 等於完全沒有正則化懲罰。",
                },
                "correct_why": "看到「自動將無關特徵權重壓成 0／特徵選擇」→ 馬上鎖定 L1（Lasso）(B)！",
            },
            "alt_answer": None,
            "concept_sources": [
                {"name": "scikit-learn: Linear Models (Ridge & Lasso)", "url": "https://scikit-learn.org/stable/modules/linear_model.html"},
                {"name": "Wikipedia: Regularization (mathematics)", "url": "https://en.wikipedia.org/wiki/Regularization_(mathematics)"},
            ],
            "module": {
                "title": "L1 vs L2 權重收斂實景與考場速判對照",
                "scene_svg": l1_l2_svg,
                "rows": [
                    {"name": "L1 正則化", "tag": "Lasso（本題正解 C）", "definition": "懲罰權重「絕對值總和」λΣ|wᵢ|", "key_diff": "把不重要特徵權重「直接壓成 0」（稀疏解／特徵選擇）。", "scenario": "特徵極多且含大量雜訊，想順便篩掉無用特徵。", "exam_rule": "絕對值、Lasso、權重歸零 → 選 L1。", "is_target": True},
                    {"name": "L2 正則化", "tag": "Ridge（脊迴歸）", "definition": "懲罰權重「平方總和」λΣwᵢ²", "key_diff": "把權重平均「縮小但不為 0」，避免單一特徵權重過大。", "scenario": "特徵共線性高、希望保留所有特徵但降低震盪。", "exam_rule": "平方、Ridge、縮小不歸零 → 選 L2。", "is_target": False},
                ],
            },
        },
        # 09
        {
            "id": q9_id,
            "filename": "(09)114.4-4.第一科.html",
            "set_label": "114.4-4.第一科",
            "q_type": "law_card",
            "diagnostics": {
                "A": "你會選 (A) 通常是看到「Protection / Assessment」覺得很像法規制度，但 DPIA 是個資處理前的「風險評估表」，不是用來做新技術測試的「創新實驗環境」。",
                "C": "你會選 (C) 通常是覺得「AI Trust Label」跟 AI 治理有關，但它指的是「信任標章／認證貼紙」，不是讓業者試行測試的實驗環境。",
                "D": "你會選 (D) 是把「審查委員會（Ethics Review Board）」當成「實驗場域」，委員會只負責倫理審查，不提供法規豁免試辦空間。",
            },
            "elimination_order": [
                {"opt": "A", "keyword": "Data Protection Impact Assessment", "reason": "DPIA 是 GDPR 的「個資影響評估」，不是實驗場域，第一個刪。"},
                {"opt": "C", "keyword": "AI Trust Label", "reason": "這是給消費者的「信任標章」，跟實驗環境無關，第二個刪。"},
                {"opt": "D", "keyword": "AI Ethics Review Board", "reason": "倫理審查委員會負責「審核把關」，不是「創新實驗」，最後刪。"},
            ],
            "correct_why": "看到「創新實驗環境」＝讓新創在主管機關監管下先試跑、暫免部分法規限制，正是「監理沙盒（Regulatory Sandbox）」，對應歐盟《AI 法案》第 57 條。",
            "correct_keywords": ["創新實驗環境", "監理沙盒", "Regulatory Sandbox"],
            "mnemonic": "創新實驗試辦區＝監理沙盒 Regulatory Sandbox（沙盒裡安全試玩）。",
            "variant_question": {
                "question": "【變形實戰】某醫院準備將病患病歷串接雲端 AI 進行大規模高風險分析，法務要求「上線前先針對個資外洩與隱私風險做書面衝擊評估」。這對應 GDPR 的哪項制度？",
                "choices": {
                    "A": "Regulatory Sandbox（監理沙盒）",
                    "B": "Data Protection Impact Assessment（DPIA）",
                    "C": "AI Trust Label（信任標章）",
                    "D": "Human-out-of-the-loop（人在迴圈外）",
                },
                "answer": "B",
                "diagnostics": {
                    "A": "監理沙盒是「在可控環境試辦創新業務」，不是處理個資前的書面衝擊評估。",
                    "C": "信任標章是對外認證標示，不是法務要求的風險評估程序。",
                    "D": "這是系統監督層級，不是 GDPR 個資法制度。",
                },
                "correct_why": "抓到關鍵字「高風險個資處理前」＋「風險衝擊評估」→ 鎖定 DPIA (B)！",
            },
            "alt_answer": None,
            "concept_sources": [
                {"name": "EU AI Act Article 57: AI Regulatory Sandboxes", "url": "https://artificialintelligenceact.eu/article/57/"},
                {"name": "全國法規資料庫：個人資料保護法", "url": "https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=H0160093"},
            ],
            "module": {
                "title": "沙盒實景示意＋四個選項法規制度完整對應",
                "scene_svg": sandbox_svg,
                "scenario_summary": "2025 年 9 月行政院《人工智慧基本法》草案提出「創新實驗環境」，讓業者在可控風險下先行測試 AI 應用，直接對標歐盟制度。",
                "key_facts": ["創新實驗環境", "受控測試場域", "參考歐盟制度"],
                "mappings": [
                    {"law_name": "GDPR 第 35 條", "article": "DPIA（資料保護影響評估）", "gist": "處理高風險個資前須做的「事前書面風險評估」。", "match": "(A) 非實驗環境，刪。", "is_target": False},
                    {"law_name": "歐盟 AI 法案 第 57 條", "article": "Regulatory Sandbox（監理沙盒）", "gist": "政府建置「受控創新實驗環境」，讓 AI 在上市前安全測試。", "match": "(B) 本題正解！", "is_target": True},
                    {"law_name": "產品／服務認證機制", "article": "AI Trust Label（信任標章）", "gist": "證明 AI 符合標準的「對外信任標章」。", "match": "(C) 非實驗環境，刪。", "is_target": False},
                    {"law_name": "組織治理機制", "article": "AI Ethics Review Board（倫理審查委員會）", "gist": "負責內部或跨界倫理審查的「審查組織」。", "match": "(D) 非實驗環境，刪。", "is_target": False},
                ],
            },
        },
        # 11
        {
            "id": q11_id,
            "filename": "(11)114.4-4.第一科.html",
            "set_label": "114.4-4.第一科",
            "q_type": "decision_tree",
            "diagnostics": {
                "A": "你會選 (A) 可能是看到「診斷疾病」覺得很 AI，但忽略了前面的「已標記的」！只要資料已有標準答案（標記），就是監督式學習。",
                "C": "你會選 (C) 可能是被「預測機率」吸引，但題幹寫「透過已知交通事故記錄」＝用過去有答案的紀錄訓練預測模型，這是標準的監督式學習。",
                "D": "你會選 (D) 通常是忘了時間序列預測也有標準答案！歷史股價本身就是已知數值（下一期真實股價可當標籤 Y），屬於監督式學習（迴歸）。",
            },
            "elimination_order": [
                {"opt": "A", "keyword": "已標記的醫療影像", "reason": "題幹直接寫出「已標記」，有標準答案＝監督式學習，第一個秒刪。"},
                {"opt": "C", "keyword": "已知交通事故記錄預測機率", "reason": "有「已知紀錄」當標籤去預測機率，屬監督式分類／迴歸，第二個刪。"},
                {"opt": "D", "keyword": "歷史股價預測未來走勢", "reason": "用過去真實股價數值預測下期數值，有連續數值目標（迴歸），最後刪。"},
            ],
            "correct_why": "完全沒有預先標記的對錯答案，純粹依使用者行為特徵自動「分群（Clustering）」，這是非監督式學習最經典的考法。",
            "correct_keywords": ["無預先標記", "用戶分群", "自動找結構"],
            "mnemonic": "有答案／預測未來＝監督式；無標籤／分群找結構＝非監督式。",
            "variant_question": {
                "question": "【變形實戰】電商平台想從大量顧客購買清單中，找出「買尿布的人常同時買啤酒」的隱藏關聯規則（資料事先未標記任何類別）。這屬於哪一種學習？",
                "choices": {
                    "A": "監督式學習（分類）",
                    "B": "監督式學習（迴歸）",
                    "C": "非監督式學習（關聯分析）",
                    "D": "強化學習（獎懲試錯）",
                },
                "answer": "C",
                "diagnostics": {
                    "A": "分類需要事先標記好的類別標籤（如正常／異常），題幹明確說「事先未標記任何類別」。",
                    "B": "迴歸是用來預測連續數值（如房價、氣溫），不是從無標籤購物籃找關聯。",
                    "D": "強化學習需要環境回饋與獎勵函數（Reward），購物籃關聯分析沒有試錯獎勵。",
                },
                "correct_why": "抓到關鍵字「未標記類別」＋「找出隱藏關聯規則」→ 非監督式學習 (C)！",
            },
            "alt_answer": None,
            "concept_sources": [
                {"name": "scikit-learn: Clustering (Unsupervised Learning)", "url": "https://scikit-learn.org/stable/modules/clustering.html"},
                {"name": "Wikipedia: Unsupervised learning", "url": "https://en.wikipedia.org/wiki/Unsupervised_learning"},
            ],
            "module": {
                "title": "自己點選樹狀分支：完成後解鎖「用戶分群實景示意圖」",
                "start": "n1",
                "post_scene_svg": clustering_scene_svg,
                "nodes": {
                    "n1": {
                        "type": "question",
                        "q": "Step 1：檢視選項中的任務，資料「是否已經有標準答案（已標記／已知結果）」或「要預測未來數值／機率」？",
                        "yes_label": "是（我有看到「已標記」或「預測」）",
                        "no_label": "否（沒有標準答案，只看資料本身）",
                        "yes": "leaf_trap1",
                        "no": "n2",
                    },
                    "leaf_trap1": {
                        "type": "leaf",
                        "is_correct": False,
                        "title": "這條路徑會指向監督式學習（A、C、D）",
                        "desc": "有「已標記（A）」、「已知紀錄預測（C）」、「歷史股價預測（D）」都有明確答案目標，屬於監督式學習！本題問「非監督式學習」，請退回重選。",
                    },
                    "n2": {
                        "type": "question",
                        "q": "Step 2：沒有標準答案後，這個任務是「靠環境試錯拿獎勵（Reward）」，還是「把資料分群／找隱藏結構」？",
                        "yes_label": "靠試錯拿獎勵",
                        "no_label": "把資料分群／找隱藏結構",
                        "yes": "leaf_rl",
                        "no": "leaf_ok",
                    },
                    "leaf_rl": {
                        "type": "leaf",
                        "is_correct": False,
                        "title": "那是強化學習（Reinforcement Learning）",
                        "desc": "強化學習是下棋、自駕車靠 Reward 學習，本題四個選項都沒有試錯獎懲情境，請退回重選！",
                    },
                    "leaf_ok": {
                        "type": "leaf",
                        "is_correct": True,
                        "title": "判斷正確！鎖定非監督式學習 → 選項 (B) 用戶分群實景如下：",
                        "desc": "無標籤＋依行為自動將用戶聚成高頻 VIP／比價敏感／流失預警三群，直接對應行銷策略。",
                    },
                },
            },
        },
        # 24
        {
            "id": q24_id,
            "filename": "(24)115.4-3.第一科.html",
            "set_label": "115.4-3.第一科",
            "q_type": "calc_steps",
            "diagnostics": {
                "A": "你會選 (A) 通常是把門檻方向記反！門檻「調高」會變嚴格，只有分數極高才判罹癌，結果是誤報變少（Precision↑），但很多真罹癌者被放走（Recall↓），跟醫師要的剛好相反！",
                "C": "你會選 (C) 通常是希望兩全其美，但在固定模型下只調門檻無法同時無代價提升 P 與 R；且題幹明確說「可接受增加後續複檢人數」，就是在暗示 Precision 可以犧牲。",
                "D": "你會選 (D) 是怕複檢人數太多，但題幹已經明確說「即使增加部分後續複檢人數也可以接受」，維持高門檻會繼續漏診 29% 的真罹癌者。",
            },
            "elimination_order": [
                {"opt": "D", "keyword": "保持目前判定門檻、避免增加複檢", "reason": "題幹明說「增加複檢可以接受」，維持現狀無法解決漏診問題，第一個刪。"},
                {"opt": "C", "keyword": "不需調整判定門檻、同步提升", "reason": "無視題幹的取捨提示，固定模型下 P 與 R 存在權衡，第二個刪。"},
                {"opt": "A", "keyword": "調高判定癌症的門檻值", "reason": "門檻調高會讓 Recall 更低（漏診更多），方向完全相反，最後刪。"},
            ],
            "correct_why": "醫師希望「及早發現更多真正罹癌病患（拉高 Recall）」且可接受「增加複檢人數（容忍 Precision 下降）」，因此應調低判定門檻值。",
            "correct_keywords": ["更多真罹癌被發現 = Recall↑", "可接受複檢 = Precision↓可容忍", "調低門檻"],
            "mnemonic": "寧可錯殺（複檢）不可放過（漏診）→ 門檻調低、Recall 升、Precision 降。",
            "variant_question": {
                "question": "【變形實戰】若改成「垃圾郵件過濾器」，使用者抱怨太多正常公司信件被誤判成垃圾信（FP 太高），希望大幅降低誤判率，即使漏掉幾封垃圾信也沒關係。分析師應如何調整門檻？",
                "choices": {
                    "A": "調低判定垃圾信的門檻，以提高 Recall",
                    "B": "調高判定垃圾信的門檻，以提高 Precision（降低誤判 FP）",
                    "C": "保持門檻不變，只增加收件夾容量",
                    "D": "將 Precision 與 Recall 同時設為 0",
                },
                "answer": "B",
                "diagnostics": {
                    "A": "調低門檻會讓更多正常信被抓進垃圾桶（FP 暴增），使用者會更生氣！",
                    "C": "不調整門檻無法改善誤判問題。",
                    "D": "無意義的干擾選項。",
                },
                "correct_why": "抓到關鍵字「不要誤判正常信（FP↓）」＝拉高 Precision → 馬上選「調高門檻值」(B)！",
            },
            "alt_answer": None,
            "concept_sources": [
                {"name": "scikit-learn: precision_recall_curve", "url": "https://scikit-learn.org/stable/modules/generated/sklearn.metrics.precision_recall_curve.html"},
                {"name": "Wikipedia: Precision and recall", "url": "https://en.wikipedia.org/wiki/Precision_and_recall"},
            ],
            "module": {
                "title": "公式先行＋拖動門檻滑桿即時看篩檢人數變化",
                "formulas": [
                    {"name": "精確率 Precision（抓到的有多準）", "expr": "Precision = TP / (TP + FP)"},
                    {"name": "召回率 Recall（真罹癌抓出幾成）", "expr": "Recall = TP / (TP + FN)"},
                ],
                "steps": [
                    {"title": "代入現況（假設 100 位真罹癌者）", "math": "Recall = 71% → 抓出 TP = 71 人、漏診 FN = 29 人", "note": "目前漏掉 29 人，但健康人被誤報複檢（FP）很少（Precision = 96%）。"},
                    {"title": "對齊題幹：少漏診、可接受複檢", "math": "要讓 TP ↑（FN ↓）⇒ 必須把陽性門檻「調低」", "note": "下方滑桿往左拖（如 0.50 → 0.30），觀察 TP 與 FP 人數變化。"},
                ],
                "threshold_sim": True,
            },
        },
    ]

    res = []
    for sp in items:
        q = bank[sp["id"]]
        sp["number"] = q["number"]
        sp["question"] = q["question"]
        sp["choices"] = q["choices"]
        sp["answer"] = q["answer"]
        sp["source_citation"] = (
            f"{q['year']} 年第 {q['session']} 次初級 AI 應用規劃師 {q['subject_label']} 第 {q['number']} 題，"
            f"原始試題 PDF：{q['source_file']}，第 {q['source_page']} 頁。"
        )
        res.append(sp)
    return res


try:
    from opencc import OpenCC
    _CC_S2TW = OpenCC("s2tw")
except ImportError:
    _CC_S2TW = None


def verify_v2(path: Path, item: dict) -> list:
    errs = []
    txt = path.read_text(encoding="utf-8")
    if f'官方答案：</strong><span class="ok-text">{item["answer"]}</span>' not in txt:
        errs.append("Official answer mismatch")
    if "一鍵顯示正解" in txt:
        errs.append("Spoiler button found")
    for dup in ["口訣：口訣：", "來源出處 來源出處"]:
        if dup in txt:
            errs.append(f"Duplicate label: {dup}")
    m_mn = re.search(r'<div class="m-label">考場速記口訣</div>\s*<div>([\s\S]*?)</div>', txt)
    if not m_mn:
        errs.append("Missing mnemonic box")
    else:
        mn = m_mn.group(1).strip()
        if (re.search(r"https?://|&#x27;|\[|\]|Wikipedia", mn, re.I)
            or mn.count("（") != mn.count("）")
            or mn.count("(") != mn.count(")")
            or mn.count("「") != mn.count("」")
            or len(mn) < 6):
            errs.append(f"Bad mnemonic: {mn[:50]}")
    if txt.count("<script>") != txt.count("</script>"):
        errs.append("Unbalanced <script> tags")
    if _CC_S2TW is not None:
        whitelist = set("台里系后准制干音于采吃床群秘占峰表布了回只卷污折")
        converted = _CC_S2TW.convert(txt)
        for a, b in zip(txt, converted):
            if a != b and a not in whitelist:
                errs.append(f"Simplified char: {a} -> {b}")
                break
    return errs


def main():
    bank = load_bank()
    items = build_all5(bank)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    DESKTOP_DIR.mkdir(parents=True, exist_ok=True)

    for item in items:
        out_path = OUT_DIR / item["filename"]
        html_str = render_v2_html(item)
        out_path.write_text(html_str, encoding="utf-8")
        errs = verify_v2(out_path, item)
        if errs:
            print(f"[FAIL] {out_path.name}: {errs}")
            sys.exit(1)
        shutil.copy2(out_path, DESKTOP_DIR / item["filename"])
        print(f"[PASS] {item['q_type']:13s} -> {out_path.name} ({len(html_str)} bytes) [copied to Desktop]")


if __name__ == "__main__":
    main()
