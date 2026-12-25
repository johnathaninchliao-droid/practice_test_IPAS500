# -*- coding: utf-8 -*-
"""Antigravity 依題型互動解題 v2 渲染器（先作答、再診斷、實景圖、無劇透互動、變形題通關）。"""

import html
import json
from typing import Any, Dict


def _e(text: Any) -> str:
    return html.escape(str(text or ""), quote=True)


def render_v2_html(q: Dict[str, Any]) -> str:
    """Render an interactive solve-first Antigravity HTML page."""
    q_type = q["q_type"]
    correct = q["answer"]
    choices = q["choices"]

    options_html = "\n".join(
        f"""<button type="button" class="opt-btn" data-opt="{_e(letter)}">
          <span class="opt-key">({_e(letter)})</span>
          <span class="opt-text">{_e(text)}</span>
        </button>"""
        for letter, text in choices.items()
    )

    elim_html = "\n".join(
        f"""<div class="elim-step">
          <span class="elim-badge">第 {idx + 1} 步刪 ({_e(st["opt"])})</span>
          <div class="elim-body">
            <div class="elim-kw">看到關鍵字：<mark>{_e(st["keyword"])}</mark></div>
            <div class="elim-why">{_e(st["reason"])}</div>
          </div>
        </div>"""
        for idx, st in enumerate(q["elimination_order"])
    )

    variant = q["variant_question"]
    var_opts_html = "\n".join(
        f"""<button type="button" class="var-opt-btn" data-vopt="{_e(letter)}">
          <span class="opt-key">({_e(letter)})</span>
          <span class="opt-text">{_e(text)}</span>
        </button>"""
        for letter, text in variant["choices"].items()
    )

    alt = q.get("alt_answer")
    if alt:
        alt_sources = "\n".join(
            f'<li><span class="src-type">【{_e(s["kind"])}】</span>'
            f'<a href="{_e(s["url"])}" target="_blank" rel="noopener">{_e(s["title"])}</a></li>'
            for s in alt.get("sources", [])
        )
        answer_check_html = f"""
        <div class="check-parallel">
          <div class="cp-row"><strong>官方答案：</strong><span class="ok-text">{_e(correct)}</span>｜<strong>網路查證另一說：</strong>{_e(alt["web_claim"])}</div>
          <div class="cp-row"><strong>差異說明：</strong>{_e(alt["diff"])}</div>
          <div class="cp-row"><strong>考場建議：</strong>{_e(alt["advice"])}</div>
          <div class="cp-row"><strong>爭議程度：</strong>{_e(alt.get("dispute_level", "中"))}</div>
          <ul class="src-list">{alt_sources}</ul>
        </div>"""
    else:
        answer_check_html = f"""
        <div class="check-ok">
          <strong>官方答案：</strong><span class="ok-text">{_e(correct)}</span>（與主流教材及公開技術文件一致，無答案爭議）。
        </div>"""

    cs_html = "\n".join(
        f'<li><a href="{_e(s["url"])}" target="_blank" rel="noopener">{_e(s["name"])}</a></li>'
        for s in q.get("concept_sources", [])
    )

    mnemonic_text = _e(q["mnemonic"]).lstrip("口訣：:")

    payload_json = json.dumps(
        {
            "correct": correct,
            "diagnostics": q["diagnostics"],
            "correct_why": q["correct_why"],
            "correct_keywords": q["correct_keywords"],
            "variant_correct": variant["answer"],
            "variant_diagnostics": variant["diagnostics"],
            "variant_correct_why": variant["correct_why"],
            "q_type": q_type,
            "module": q["module"],
        },
        ensure_ascii=False,
    )

    if q_type == "slider":
        interactive_inner = _slider_markup(q["module"])
    elif q_type == "decision_tree":
        interactive_inner = _tree_markup(q["module"])
    elif q_type == "compare_table":
        interactive_inner = _compare_markup(q["module"])
    elif q_type == "law_card":
        interactive_inner = _law_markup(q["module"])
    elif q_type == "calc_steps":
        interactive_inner = _calc_markup(q["module"])
    else:
        raise ValueError(f"Unsupported v2 type: {q_type}")

    return f"""<!doctype html>
<html lang="zh-Hant">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Antigravity 互動解題｜{_e(q["set_label"])} 第 {q["number"]} 題</title>
  <style>
    :root {{
      --bg: #0b1220;
      --surface: #111a2e;
      --surface-2: #0f172a;
      --ink: #f1f5f9;
      --muted: #94a3b8;
      --border: #283548;
      --green: #22c55e;
      --green-bg: #052e16;
      --red: #ef4444;
      --red-bg: #450a0a;
      --orange: #f59e0b;
      --orange-bg: #451a03;
      --blue: #3b82f6;
      --blue-bg: #0f1e3d;
      --purple: #a855f7;
      --purple-bg: #2e1065;
      --cyan: #06b6d4;
      --cyan-bg: #083344;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      padding: 18px 14px 48px;
      background: var(--bg);
      color: var(--ink);
      font-family: "Noto Sans TC", "Microsoft JhengHei", "PingFang TC", system-ui, -apple-system, sans-serif;
      line-height: 1.65;
      font-size: 16px;
    }}
    .wrap {{ max-width: 920px; margin: 0 auto; display: flex; flex-direction: column; gap: 16px; }}
    .card {{
      background: var(--surface);
      border: 1.5px solid var(--border);
      border-radius: 16px;
      padding: 18px;
    }}
    .card-blue {{ border-color: #2563eb; background: #0f1c36; }}
    .card-cyan {{ border-color: #0891b2; background: #0b1c2c; }}
    .card-purple {{ border-color: #7e22ce; background: #18112b; }}
    .card-orange {{ border-color: #d97706; background: #1c160c; }}
    .card-green {{ border-color: #16a34a; background: #062112; }}
    .meta-row {{ display: flex; flex-wrap: wrap; gap: 8px; align-items: center; margin-bottom: 12px; }}
    .badge {{
      display: inline-flex; align-items: center; padding: 4px 10px; border-radius: 999px;
      font-size: 13px; font-weight: 700;
    }}
    .badge-brand {{ background: #1e293b; color: #e2e8f0; border: 1px solid #475569; }}
    .badge-blue {{ background: var(--blue-bg); color: #93c5fd; border: 1px solid var(--blue); }}
    .badge-cyan {{ background: var(--cyan-bg); color: #67e8f9; border: 1px solid var(--cyan); }}
    .badge-purple {{ background: var(--purple-bg); color: #d8b4fe; border: 1px solid var(--purple); }}
    .badge-orange {{ background: var(--orange-bg); color: #fcd34d; border: 1px solid var(--orange); }}
    .badge-green {{ background: var(--green-bg); color: #86efac; border: 1px solid var(--green); }}
    .badge-red {{ background: var(--red-bg); color: #fca5a5; border: 1px solid var(--red); }}

    .section-head {{ display: flex; flex-wrap: wrap; align-items: center; gap: 10px; margin-bottom: 12px; }}
    .section-head h2 {{ margin: 0; font-size: 18px; color: #f8fafc; flex: 1; }}
    h1 {{ margin: 0 0 14px; font-size: 20px; line-height: 1.5; color: #ffffff; font-weight: 700; }}

    .lock-hint {{
      background: rgba(59, 130, 246, 0.14);
      border: 1px dashed #60a5fa;
      color: #bfdbfe;
      border-radius: 10px;
      padding: 10px 14px;
      font-size: 14.5px;
      margin-bottom: 12px;
      text-align: center;
    }}

    .opts-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }}
    .opt-btn, .var-opt-btn {{
      display: flex; gap: 10px; align-items: flex-start; text-align: left;
      background: var(--surface-2); color: var(--ink); border: 1.5px solid #334155;
      border-radius: 12px; padding: 13px 14px; font-size: 15.5px; line-height: 1.5;
      cursor: pointer; min-height: 54px; transition: all 0.15s;
    }}
    .opt-btn:hover, .var-opt-btn:hover {{ border-color: var(--blue); transform: translateY(-1px); }}
    .opt-btn.is-ok, .var-opt-btn.is-ok {{ border-color: var(--green); background: var(--green-bg); color: #dcfce7; }}
    .opt-btn.is-bad, .var-opt-btn.is-bad {{ border-color: var(--red); background: var(--red-bg); color: #fee2e2; }}
    .opt-key {{ font-weight: 900; color: #93c5fd; flex-shrink: 0; }}

    .unlocked-area {{ display: none; flex-direction: column; gap: 16px; }}
    .unlocked-area.show {{ display: flex; }}

    .diag-box {{
      border-radius: 14px; padding: 16px; border: 2px solid;
    }}
    .diag-box.ok {{ background: var(--green-bg); border-color: var(--green); }}
    .diag-box.bad {{ background: var(--red-bg); border-color: var(--red); }}
    .diag-title {{ font-size: 18px; font-weight: 900; margin-bottom: 6px; }}

    /* Elimination order */
    .elim-list {{ display: flex; flex-direction: column; gap: 10px; }}
    .elim-step {{
      display: flex; gap: 12px; align-items: flex-start;
      background: var(--surface-2); border: 1px solid #334155; border-radius: 12px; padding: 12px;
    }}
    .elim-badge {{
      background: var(--red-bg); color: #fca5a5; border: 1px solid var(--red);
      font-weight: 800; font-size: 13px; padding: 4px 10px; border-radius: 999px; white-space: nowrap;
    }}
    .elim-kw mark {{
      background: rgba(245, 158, 11, 0.25); color: #fde68a; padding: 1px 6px; border-radius: 4px; font-weight: 700;
    }}
    .elim-why {{ font-size: 14.5px; color: #cbd5e1; margin-top: 4px; }}
    .final-lock {{
      margin-top: 10px; background: var(--green-bg); border: 1.5px solid var(--green);
      border-radius: 12px; padding: 12px 14px; color: #dcfce7;
    }}
    .kw-pills {{ display: flex; flex-wrap: wrap; gap: 8px; margin-top: 8px; }}
    .kw-pill {{
      background: #14532d; color: #86efac; border: 1px solid #22c55e;
      padding: 3px 10px; border-radius: 999px; font-size: 13.5px; font-weight: 700;
    }}

    /* Mnemonic */
    .mnemonic-box {{
      background: linear-gradient(135deg, #f59e0b 0%, #fbbf24 100%);
      color: #111827; border-radius: 16px; padding: 16px 20px;
      font-size: 19px; font-weight: 900; text-align: center;
    }}
    .m-label {{
      display: inline-block; background: #111827; color: #fbbf24;
      font-size: 12px; padding: 2px 10px; border-radius: 999px; margin-bottom: 6px;
    }}

    /* SVG Scene Box */
    .svg-stage {{
      background: #070d19; border: 1px solid #334155; border-radius: 12px; padding: 10px; margin-bottom: 12px;
      overflow: hidden;
    }}
    .svg-stage svg {{ width: 100%; height: auto; display: block; }}

    /* Slider */
    .slider-top {{ display: flex; justify-content: space-between; align-items: center; font-weight: 700; margin-bottom: 6px; }}
    .slider-readout {{ font-size: 22px; color: #67e8f9; font-variant-numeric: tabular-nums; }}
    input[type="range"] {{ width: 100%; height: 32px; accent-color: var(--cyan); cursor: pointer; }}
    .metrics-row {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; margin: 10px 0; }}
    .metric-box {{
      background: var(--surface-2); border: 1px solid #334155; border-radius: 10px; padding: 10px; text-align: center;
    }}
    .metric-val {{ font-size: 19px; font-weight: 900; color: #67e8f9; }}
    .metric-lbl {{ font-size: 12.5px; color: var(--muted); }}
    .slider-live-box {{
      background: var(--surface-2); border: 1px solid #0891b2; border-radius: 12px; padding: 14px;
    }}

    /* Tree */
    .mini-btn {{
      background: transparent; border: 1px solid #64748b; color: #cbd5e1; border-radius: 8px;
      padding: 6px 12px; font-size: 13.5px; font-weight: 700; cursor: pointer; min-height: 38px;
    }}
    .tree-trail {{ display: flex; flex-direction: column; gap: 8px; margin-bottom: 10px; }}
    .trail-step {{
      display: flex; flex-wrap: wrap; justify-content: space-between; gap: 8px;
      background: rgba(168, 85, 247, 0.14); border: 1px solid #6b21a8; border-radius: 10px; padding: 9px 12px;
    }}
    .trail-ans {{ font-weight: 800; padding: 2px 10px; border-radius: 999px; font-size: 13px; }}
    .trail-ans.yes {{ background: var(--green-bg); color: #86efac; border: 1px solid var(--green); }}
    .trail-ans.no {{ background: var(--red-bg); color: #fca5a5; border: 1px solid var(--red); }}
    .tree-current {{ background: var(--surface-2); border: 1.5px solid var(--purple); border-radius: 12px; padding: 15px; }}
    .tree-q {{ font-size: 16.5px; font-weight: 700; margin-bottom: 12px; color: #fff; }}
    .tree-btns {{ display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }}
    .tree-btn {{ min-height: 46px; border-radius: 10px; font-size: 15px; font-weight: 800; cursor: pointer; border: 1.5px solid; }}
    .tree-btn.yes {{ background: var(--green-bg); color: #86efac; border-color: var(--green); }}
    .tree-btn.no {{ background: var(--red-bg); color: #fca5a5; border-color: var(--red); }}
    .tree-diag {{
      margin-top: 10px; background: var(--red-bg); border: 1.5px solid var(--red); border-radius: 12px; padding: 14px;
    }}
    .tree-leaf-ok {{
      background: var(--green-bg); border: 2px solid var(--green); border-radius: 12px; padding: 14px;
    }}

    /* Compare Table */
    .table-scroll {{ overflow-x: auto; }}
    .cmp-table {{ width: 100%; border-collapse: collapse; min-width: 600px; font-size: 14.5px; }}
    .cmp-table th {{ background: #164e63; color: #ecfeff; text-align: left; padding: 10px; border: 1px solid #0e7490; }}
    .cmp-table td {{ padding: 10px; border: 1px solid #334155; vertical-align: top; }}
    .cmp-table tr.row-ok {{ background: rgba(34, 197, 94, 0.14); }}
    .col-diff {{ color: #fde68a; font-weight: 600; }}
    .col-rule {{ color: #86efac; }}

    /* Law Card */
    .scenario-card {{ background: var(--surface-2); border: 1px solid #3b82f6; border-radius: 12px; padding: 14px; margin-bottom: 12px; }}
    .fact-row {{ display: flex; flex-wrap: wrap; gap: 8px; margin-top: 8px; }}
    .fact-pill {{ background: #1e3a8a; color: #bfdbfe; padding: 4px 10px; border-radius: 999px; font-size: 13px; font-weight: 700; }}
    .law-list {{ display: flex; flex-direction: column; gap: 10px; }}
    .law-row {{
      background: var(--surface-2); border: 1px solid #334155; border-radius: 12px; padding: 12px;
      display: grid; grid-template-columns: 1fr 1.2fr 1.2fr; gap: 10px;
    }}
    .law-row.is-target {{ border-color: var(--green); background: rgba(34, 197, 94, 0.1); }}
    .law-name {{ display: block; font-weight: 800; color: #93c5fd; }}
    .law-article {{ display: block; font-size: 13px; color: #fde68a; }}

    /* Calc Steps */
    .formula-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 10px; margin-bottom: 12px; }}
    .formula-pill {{ background: var(--surface-2); border: 1px solid var(--orange); border-radius: 10px; padding: 10px 12px; }}
    .f-name {{ display: block; font-size: 13px; color: #fcd34d; font-weight: 700; margin-bottom: 4px; }}
    .calc-steps {{ display: flex; flex-direction: column; gap: 10px; margin-top: 12px; }}
    .calc-step {{
      display: flex; gap: 12px; align-items: flex-start;
      background: var(--surface-2); border: 1px solid #475569; border-radius: 12px; padding: 12px;
    }}
    .step-num {{ background: var(--orange); color: #111; font-weight: 900; padding: 3px 10px; border-radius: 999px; font-size: 13px; white-space: nowrap; }}
    .step-math {{ font-family: Consolas, monospace; color: #93c5fd; margin: 4px 0; }}

    /* Variant Challenge */
    .var-feedback {{ margin-top: 12px; border-radius: 12px; padding: 14px; display: none; border: 1.5px solid; }}
    .var-feedback.show {{ display: block; }}
    .var-feedback.ok {{ background: var(--green-bg); border-color: var(--green); }}
    .var-feedback.bad {{ background: var(--red-bg); border-color: var(--red); }}
    .clear-banner {{
      display: none; margin-top: 12px; background: linear-gradient(135deg, #16a34a 0%, #22c55e 100%);
      color: #052e16; font-weight: 900; font-size: 18px; text-align: center; padding: 14px; border-radius: 12px;
    }}
    .clear-banner.show {{ display: block; }}

    .check-card {{ border-color: #f59e0b; background: #171411; }}
    .ok-text {{ color: #4ade80; font-weight: 900; }}
    .src-card {{ background: var(--surface-2); font-size: 14.5px; color: #cbd5e1; }}
    .src-list {{ margin: 6px 0 0; padding-left: 18px; }}
    .src-list a {{ color: #7dd3fc; overflow-wrap: anywhere; word-break: break-word; }}

    @media (max-width: 640px) {{
      .opts-grid, .metrics-row, .tree-btns, .law-row {{ grid-template-columns: 1fr; }}
      h1 {{ font-size: 18px; }}
    }}
  </style>
</head>
<body>
  <main class="wrap">
    <!-- 第一屏：只顯示題目與四個選項，不劇透任何答案／題眼／口訣 -->
    <section class="card card-blue" aria-label="第一屏：先作答">
      <div class="meta-row">
        <span class="badge badge-brand">Antigravity 實戰解題</span>
        <span class="badge badge-blue">{_e(q["set_label"])} 第 {q["number"]} 題</span>
      </div>
      <h1>{_e(q["question"])}</h1>
      <div class="lock-hint" id="ag-lock-hint">請先選一個答案，才會解鎖「誤選診斷、30 秒刪去順序、實景互動與變形題」</div>
      <div class="opts-grid" id="ag-opts-grid">
        {options_html}
      </div>
    </section>

    <!-- 作答後才依序解鎖 -->
    <div class="unlocked-area" id="ag-unlocked">
      <section class="diag-box" id="ag-diag-box" role="status" aria-live="polite"></section>

      <section class="card" aria-label="考場 30 秒刪除順序">
        <div class="section-head">
          <span class="badge badge-red">30 秒刪去法</span>
          <h2>考場刪除順序（先刪誰 → 鎖定正解）</h2>
        </div>
        <div class="elim-list">
          {elim_html}
        </div>
        <div class="final-lock">
          <div><strong>最後鎖定正解 ({_e(correct)})：</strong>{_e(q["correct_why"])}</div>
          <div class="kw-pills">
            {"".join(f'<span class="kw-pill">{_e(k)}</span>' for k in q["correct_keywords"])}
          </div>
        </div>
      </section>

      <section class="mnemonic-box" aria-label="考場口訣">
        <div class="m-label">考場速記口訣</div>
        <div>{mnemonic_text}</div>
      </section>

      {interactive_inner}

      <section class="card card-orange" aria-label="變形題實戰">
        <div class="section-head">
          <span class="badge badge-orange">變形題通關</span>
          <h2>換個情境再選一次（答對才算完成）</h2>
        </div>
        <p style="font-size:16.5px; color:#fef3c7; margin:0 0 12px;"><strong>{_e(variant["question"])}</strong></p>
        <div class="opts-grid" id="ag-var-grid">
          {var_opts_html}
        </div>
        <div class="var-feedback" id="ag-var-feedback" role="status" aria-live="polite"></div>
        <div class="clear-banner" id="ag-clear-banner">本題＋變形題全部通關完成！</div>
      </section>

      <section class="card check-card" aria-label="答案查核">
        <div class="section-head">
          <span class="badge badge-orange">答案查核</span>
          <h2>官方基準與網路查證</h2>
        </div>
        {answer_check_html}
      </section>

      <footer class="card src-card" aria-label="來源出處">
        <div class="section-head">
          <span class="badge badge-brand">來源出處</span>
          <h2>題目與概念依據</h2>
        </div>
        <div><strong>題目來源：</strong>{_e(q["source_citation"])}</div>
        <div style="margin-top:8px;"><strong>概念出處：</strong><ul class="src-list">{cs_html}</ul></div>
      </footer>
    </div>
  </main>

  <script>
    (function() {{
      var data = {payload_json};
      var unlocked = document.getElementById("ag-unlocked");
      var lockHint = document.getElementById("ag-lock-hint");
      var diagBox = document.getElementById("ag-diag-box");
      var optBtns = document.querySelectorAll("#ag-opts-grid .opt-btn");
      var answered = false;

      optBtns.forEach(function(btn) {{
        btn.addEventListener("click", function() {{
          var picked = btn.getAttribute("data-opt");
          optBtns.forEach(function(b) {{
            var o = b.getAttribute("data-opt");
            b.classList.remove("is-ok", "is-bad");
            if (o === data.correct) b.classList.add("is-ok");
            else if (o === picked) b.classList.add("is-bad");
          }});
          var isOk = picked === data.correct;
          diagBox.className = "diag-box " + (isOk ? "ok" : "bad");
          if (isOk) {{
            diagBox.innerHTML =
              '<div class="diag-title">答對了！你選了 (' + picked + ')</div>' +
              '<div>' + data.correct_why + '</div>';
          }} else {{
            diagBox.innerHTML =
              '<div class="diag-title">你選了 (' + picked + ')，為什麼會選錯？</div>' +
              '<div>' + (data.diagnostics[picked] || "") + '</div>';
          }}
          if (!answered) {{
            answered = true;
            lockHint.textContent = "已解鎖以下解析與互動模擬，請繼續完成底部的「變形題」才算通關！";
            unlocked.classList.add("show");
          }}
          diagBox.scrollIntoView({{ behavior: "smooth", block: "nearest" }});
        }});
      }});

      // Variant question
      var varBtns = document.querySelectorAll("#ag-var-grid .var-opt-btn");
      var varFb = document.getElementById("ag-var-feedback");
      var clearBanner = document.getElementById("ag-clear-banner");
      var varCleared = false;
      varBtns.forEach(function(btn) {{
        btn.addEventListener("click", function() {{
          var vpicked = btn.getAttribute("data-vopt");
          var ok = vpicked === data.variant_correct;
          varBtns.forEach(function(b) {{
            var o = b.getAttribute("data-vopt");
            b.classList.remove("is-ok", "is-bad");
            if (ok && o === data.variant_correct) b.classList.add("is-ok");
            else if (!ok && o === vpicked) b.classList.add("is-bad");
          }});
          varFb.className = "var-feedback show " + (ok ? "ok" : "bad");
          if (ok) {{
            varFb.innerHTML = '<strong>變形題答對！</strong> ' + data.variant_correct_why;
            varCleared = true;
            clearBanner.classList.add("show");
          }} else {{
            varFb.innerHTML = '<strong>再想一下！你選了 (' + vpicked + ')：</strong> ' + (data.variant_diagnostics[vpicked] || "") + '（請重選）';
          }}
        }});
      }});

      if (data.q_type === "slider") {{
        _initSlider(data.module);
      }} else if (data.q_type === "decision_tree") {{
        _initTree(data.module);
      }} else if (data.q_type === "calc_steps" && data.module && data.module.threshold_sim) {{
        _initCalcSlider(data.module.threshold_sim);
      }}

      function _initSlider(mod) {{
        var slider = document.getElementById("ag-slider");
        var valEl = document.getElementById("ag-slider-val");
        var mAuto = document.getElementById("ag-m-auto");
        var mHuman = document.getElementById("ag-m-human");
        var mDelay = document.getElementById("ag-m-delay");
        var liveBox = document.getElementById("ag-slider-live");
        var svgEl = document.getElementById("ag-scene-svg");

        function update() {{
          var v = Number(slider.value);
          valEl.textContent = v + "%";
          var autoPct = 100 - v;
          var humanReviews = Math.round(v * 10);
          var delaySec = v <= 33 ? "0.2 秒（無人工介入）" : (v <= 66 ? "2 秒（抽查／異常可秒斷）" : "180 秒（逐筆排隊等簽核）");
          mAuto.textContent = autoPct + "%";
          mHuman.textContent = humanReviews + " 筆/千筆";
          mDelay.textContent = delaySec;

          var z = mod.zones[0];
          for (var i = 0; i < mod.zones.length; i++) {{
            if (v >= mod.zones[i].min && v <= mod.zones[i].max) {{ z = mod.zones[i]; break; }}
          }}
          liveBox.innerHTML =
            '<div style="font-weight:800; color:#67e8f9; font-size:16px; margin-bottom:4px;">' + z.name + '</div>' +
            '<div style="margin-bottom:6px;"><strong>現場情境（以銀行核貸 AI 為例）：</strong>' + z.scene + '</div>' +
            '<div style="color:#fde68a;"><strong>對應考題寫法：</strong>' + z.exam_phrase + '</div>';

          // Update SVG diagram dynamically
          var roleX = z.mode === "out" ? 640 : (z.mode === "over" ? 370 : 370);
          var roleY = z.mode === "out" ? 44 : (z.mode === "over" ? 36 : 134);
          var gateActive = z.mode === "in";
          var superActive = z.mode === "over";
          var outActive = z.mode === "out";
          svgEl.innerHTML =
            '<rect x="10" y="10" width="740" height="200" rx="12" fill="#0b1324" stroke="#1e293b"/>' +
            '<rect x="30" y="115" width="130" height="56" rx="10" fill="#1e3a8a" stroke="#3b82f6" stroke-width="2"/>' +
            '<text x="95" y="140" fill="#fff" font-size="14" font-weight="700" text-anchor="middle">資料輸入</text>' +
            '<text x="95" y="158" fill="#93c5fd" font-size="12" text-anchor="middle">1,000 筆申請</text>' +
            '<line x1="160" y1="143" x2="210" y2="143" stroke="#60a5fa" stroke-width="3"/>' +
            '<rect x="210" y="115" width="150" height="56" rx="10" fill="#0f172a" stroke="#06b6d4" stroke-width="2"/>' +
            '<text x="285" y="140" fill="#fff" font-size="14" font-weight="700" text-anchor="middle">AI 引擎決策</text>' +
            '<text x="285" y="158" fill="#67e8f9" font-size="12" text-anchor="middle">自動率 ' + autoPct + '%</text>' +
            (gateActive
              ? '<line x1="360" y1="143" x2="405" y2="143" stroke="#f59e0b" stroke-width="3"/>' +
                '<rect x="405" y="110" width="160" height="66" rx="10" fill="#052e16" stroke="#22c55e" stroke-width="2.5"/>' +
                '<text x="485" y="138" fill="#86efac" font-size="14" font-weight="800" text-anchor="middle">人類逐筆把關</text>' +
                '<text x="485" y="158" fill="#dcfce7" font-size="12" text-anchor="middle">不批准就不執行</text>' +
                '<line x1="565" y1="143" x2="605" y2="143" stroke="#22c55e" stroke-width="3"/>'
              : '<line x1="360" y1="143" x2="605" y2="143" stroke="#22c55e" stroke-width="3"/>') +
            '<rect x="605" y="115" width="125" height="56" rx="10" fill="#1e293b" stroke="#94a3b8" stroke-width="2"/>' +
            '<text x="667" y="140" fill="#fff" font-size="14" font-weight="700" text-anchor="middle">執行結果</text>' +
            '<text x="667" y="158" fill="#cbd5e1" font-size="12" text-anchor="middle">延遲 ' + (v<=33?"0.2s":v<=66?"2s":"180s") + '</text>' +
            (superActive
              ? '<rect x="245" y="24" width="250" height="54" rx="10" fill="#083344" stroke="#06b6d4" stroke-width="2.5"/>' +
                '<text x="370" y="47" fill="#67e8f9" font-size="14" font-weight="800" text-anchor="middle">人類在迴圈上方監督</text>' +
                '<text x="370" y="66" fill="#cffafe" font-size="12" text-anchor="middle">日常監控儀表板・隨時可按暫停修正</text>' +
                '<path d="M370 78 L370 112" stroke="#06b6d4" stroke-width="2.5" stroke-dasharray="5,4"/>'
              : '') +
            (outActive
              ? '<rect x="520" y="24" width="210" height="54" rx="10" fill="#450a0a" stroke="#ef4444" stroke-width="2.5"/>' +
                '<text x="625" y="47" fill="#fca5a5" font-size="14" font-weight="800" text-anchor="middle">人類在迴圈外待命</text>' +
                '<text x="625" y="66" fill="#fee2e2" font-size="12" text-anchor="middle">平時不管・出重大異常才事後接手</text>' +
                '<path d="M625 78 L667 112" stroke="#ef4444" stroke-width="2" stroke-dasharray="4,4"/>'
              : '');
        }}
        slider.addEventListener("input", update);
        update();
      }}

      function _initTree(mod) {{
        var box = document.getElementById("ag-tree-box");
        var resetBtn = document.getElementById("ag-tree-reset");
        var history = [];

        function render(cid) {{
          var html = '<div class="tree-trail">';
          for (var i = 0; i < history.length; i++) {{
            var h = history[i];
            html += '<div class="trail-step"><span>Step ' + (i + 1) + '：' + h.q + '</span>' +
              '<span class="trail-ans ' + h.dir + '">' + h.label + '</span></div>';
          }}
          html += '</div>';
          var n = mod.nodes[cid];
          if (n.type === "question") {{
            html += '<div class="tree-current">' +
              '<div style="font-size:13px; color:#d8b4fe; font-weight:700;">第 ' + (history.length + 1) + ' 步判斷</div>' +
              '<div class="tree-q">' + n.q + '</div>' +
              '<div class="tree-btns">' +
                '<button type="button" class="tree-btn yes" data-dir="yes">' + n.yes_label + '</button>' +
                '<button type="button" class="tree-btn no" data-dir="no">' + n.no_label + '</button>' +
              '</div></div>';
          }} else if (n.is_correct) {{
            html += '<div class="tree-leaf-ok">' +
              '<div style="font-weight:900; font-size:17px; color:#86efac; margin-bottom:6px;">' + n.title + '</div>' +
              '<div style="margin-bottom:12px;">' + n.desc + '</div>' +
              (mod.post_scene_svg ? '<div class="svg-stage" style="margin-bottom:0;">' + mod.post_scene_svg + '</div>' : '') +
              '</div>';
          }} else {{
            html += '<div class="tree-diag">' +
              '<div style="font-weight:900; font-size:17px; color:#fca5a5; margin-bottom:6px;">走錯分支診斷：' + n.title + '</div>' +
              '<div style="margin-bottom:10px;">' + n.desc + '</div>' +
              '<button type="button" class="mini-btn" id="ag-tree-back">退回上一步重選</button>' +
              '</div>';
          }}
          box.innerHTML = html;
          box.querySelectorAll(".tree-btn").forEach(function(b) {{
            b.addEventListener("click", function() {{
              var d = b.getAttribute("data-dir");
              var lbl = d === "yes" ? n.yes_label : n.no_label;
              history.push({{ cid: cid, q: n.q, dir: d, label: lbl }});
              render(d === "yes" ? n.yes : n.no);
            }});
          }});
          var backBtn = document.getElementById("ag-tree-back");
          if (backBtn) {{
            backBtn.addEventListener("click", function() {{
              var prev = history.pop();
              render(prev ? prev.cid : mod.start);
            }});
          }}
        }}
        resetBtn.addEventListener("click", function() {{ history = []; render(mod.start); }});
        render(mod.start);
      }}

      function _initCalcSlider(sim) {{
        var slider = document.getElementById("ag-calc-slider");
        var valEl = document.getElementById("ag-calc-val");
        var outBox = document.getElementById("ag-calc-live");
        var svgEl = document.getElementById("ag-calc-svg");
        function update() {{
          var th = Number(slider.value) / 100;
          valEl.textContent = th.toFixed(2);
          // Simulated cohort: 100 true cancer patients + 900 healthy
          // Lower threshold -> higher TP, lower FN, higher FP
          var tp = Math.min(99, Math.max(40, Math.round(96 - (th - 0.1) * 55)));
          var fn = 100 - tp;
          var fp = Math.max(1, Math.round(120 * Math.pow(1 - th, 2.2)));
          var prec = (tp / (tp + fp) * 100).toFixed(1);
          var rec = (tp / (tp + fn) * 100).toFixed(1);
          outBox.innerHTML =
            '<div class="metrics-row">' +
              '<div class="metric-box"><div class="metric-val" style="color:#4ade80;">' + tp + ' / 100</div><div class="metric-lbl">抓出真罹癌 (TP)</div></div>' +
              '<div class="metric-box"><div class="metric-val" style="color:#fca5a5;">' + fn + ' 人</div><div class="metric-lbl">漏診放走 (FN)</div></div>' +
              '<div class="metric-box"><div class="metric-val" style="color:#fde68a;">' + fp + ' 人</div><div class="metric-lbl">後續複檢誤報 (FP)</div></div>' +
            '</div>' +
            '<div style="text-align:center; font-weight:800; color:#f8fafc;">Precision = ' + prec + '% ｜ Recall = ' + rec + '%（' + (th < 0.45 ? '門檻調低：Recall 升、漏診減少，複檢人數增加' : (th > 0.55 ? '門檻調高：Precision 升，但漏診變多' : '預設門檻 0.50 基準狀態')) + '）</div>';
          var tpW = Math.round(tp * 4.2);
          var fnW = Math.round(fn * 4.2);
          var fpW = Math.min(420, Math.round(fp * 3.5));
          svgEl.innerHTML =
            '<rect x="8" y="8" width="744" height="154" rx="12" fill="#0b1324" stroke="#1e293b"/>' +
            '<text x="24" y="42" fill="#86efac" font-size="14" font-weight="700">真罹癌被抓出 (TP): ' + tp + ' 人</text>' +
            '<rect x="240" y="26" width="' + tpW + '" height="22" rx="6" fill="#22c55e"/>' +
            '<text x="24" y="84" fill="#fca5a5" font-size="14" font-weight="700">真罹癌被漏掉 (FN): ' + fn + ' 人</text>' +
            '<rect x="240" y="68" width="' + fnW + '" height="22" rx="6" fill="#ef4444"/>' +
            '<text x="24" y="126" fill="#fde68a" font-size="14" font-weight="700">健康人須複檢 (FP): ' + fp + ' 人</text>' +
            '<rect x="240" y="110" width="' + fpW + '" height="22" rx="6" fill="#f59e0b"/>';
        }}
        slider.addEventListener("input", update);
        update();
      }}
    }})();
  </script>
</body>
</html>
"""


def _slider_markup(mod: Dict[str, Any]) -> str:
    return f"""
    <section class="card card-cyan" aria-label="互動實景模擬">
      <div class="section-head">
        <span class="badge badge-cyan">實景模擬滑桿</span>
        <h2>{_e(mod["title"])}</h2>
      </div>
      <div class="svg-stage">
        <svg id="ag-scene-svg" viewBox="0 0 760 220" role="img" aria-label="人類監督機制實景示意圖"></svg>
      </div>
      <div class="slider-top">
        <label for="ag-slider">{_e(mod["param_label"])}</label>
        <span class="slider-readout" id="ag-slider-val">50%</span>
      </div>
      <input id="ag-slider" type="range" min="0" max="100" value="50" step="1">
      <div class="metrics-row">
        <div class="metric-box"><div class="metric-val" id="ag-m-auto">50%</div><div class="metric-lbl">AI 自動執行率</div></div>
        <div class="metric-box"><div class="metric-val" id="ag-m-human">500 筆/千筆</div><div class="metric-lbl">人工介入／抽查量</div></div>
        <div class="metric-box"><div class="metric-val" id="ag-m-delay">2 秒</div><div class="metric-lbl">決策延遲時間</div></div>
      </div>
      <div class="slider-live-box" id="ag-slider-live" role="status" aria-live="polite"></div>
    </section>"""


def _tree_markup(mod: Dict[str, Any]) -> str:
    return f"""
    <section class="card card-purple" aria-label="決策樹互動診斷">
      <div class="section-head">
        <span class="badge badge-purple">互動決策樹（無劇透）</span>
        <h2>{_e(mod["title"])}</h2>
        <button type="button" class="mini-btn" id="ag-tree-reset">重新判斷</button>
      </div>
      <div id="ag-tree-box"></div>
    </section>"""


def _compare_markup(mod: Dict[str, Any]) -> str:
    rows_html = "\n".join(
        f"""<tr class="{"row-ok" if r.get("is_target") else ""}">
          <td><strong>{_e(r["name"])}</strong><div style="font-size:12px; color:#67e8f9;">{_e(r.get("tag", ""))}</div></td>
          <td>{_e(r["definition"])}</td>
          <td class="col-diff">{_e(r["key_diff"])}</td>
          <td>{_e(r["scenario"])}</td>
          <td class="col-rule">{_e(r["exam_rule"])}</td>
        </tr>"""
        for r in mod.get("rows", [])
    )
    svg_block = f'<div class="svg-stage">{mod["scene_svg"]}</div>' if mod.get("scene_svg") else ""
    return f"""
    <section class="card card-cyan" aria-label="實景對照表">
      <div class="section-head">
        <span class="badge badge-cyan">實景對照</span>
        <h2>{_e(mod["title"])}</h2>
      </div>
      {svg_block}
      <div class="table-scroll">
        <table class="cmp-table">
          <thead>
            <tr><th>項目</th><th>定義</th><th>關鍵差異（易混淆處）</th><th>適用情境</th><th>考場判準</th></tr>
          </thead>
          <tbody>{rows_html}</tbody>
        </table>
      </div>
    </section>"""


def _law_markup(mod: Dict[str, Any]) -> str:
    facts = "".join(f'<span class="fact-pill">{_e(f)}</span>' for f in mod.get("key_facts", []))
    rows = "\n".join(
        f"""<div class="law-row {"is-target" if m.get("is_target") else ""}">
          <div><span class="law-name">{_e(m["law_name"])}</span><span class="law-article">{_e(m["article"])}</span></div>
          <div>{_e(m["gist"])}</div>
          <div><strong>對應選項：</strong>{_e(m["match"])}</div>
        </div>"""
        for m in mod.get("mappings", [])
    )
    svg_block = f'<div class="svg-stage">{mod["scene_svg"]}</div>' if mod.get("scene_svg") else ""
    return f"""
    <section class="card card-blue" aria-label="情境卡與全選項條文對照">
      <div class="section-head">
        <span class="badge badge-blue">實景情境＋四選項條文對應</span>
        <h2>{_e(mod["title"])}</h2>
      </div>
      {svg_block}
      <div class="scenario-card">
        <div>{_e(mod.get("scenario_summary", ""))}</div>
        <div class="fact-row">{facts}</div>
      </div>
      <div class="law-list">{rows}</div>
    </section>"""


def _calc_markup(mod: Dict[str, Any]) -> str:
    formulas = "".join(
        f'<div class="formula-pill"><span class="f-name">{_e(f["name"])}</span><code>{_e(f["expr"])}</code></div>'
        for f in mod.get("formulas", [])
    )
    steps = "".join(
        f"""<div class="calc-step">
          <span class="step-num">Step {idx + 1}</span>
          <div>
            <div style="font-weight:800; color:#fef3c7;">{_e(st["title"])}</div>
            <div class="step-math">{_e(st["math"])}</div>
            <div style="font-size:14.5px; color:#cbd5e1;">{_e(st["note"])}</div>
          </div>
        </div>"""
        for idx, st in enumerate(mod.get("steps", []))
    )
    sim_html = ""
    if mod.get("threshold_sim"):
        sim_html = """
        <div style="margin-top:14px; padding-top:14px; border-top:1px solid #475569;">
          <div class="slider-top">
            <label for="ag-calc-slider">拖動判定門檻（Threshold），即時看癌症篩檢人數變化</label>
            <span class="slider-readout" id="ag-calc-val">0.50</span>
          </div>
          <input id="ag-calc-slider" type="range" min="15" max="85" value="50" step="5">
          <div class="svg-stage" style="margin-top:8px;">
            <svg id="ag-calc-svg" viewBox="0 0 760 170" role="img" aria-label="門檻調整即時人數長條圖"></svg>
          </div>
          <div id="ag-calc-live" role="status" aria-live="polite"></div>
        </div>"""
    return f"""
    <section class="card card-orange" aria-label="公式推演與門檻即時模擬">
      <div class="section-head">
        <span class="badge badge-orange">公式推論＋即時人數模擬</span>
        <h2>{_e(mod["title"])}</h2>
      </div>
      <div class="formula-grid">{formulas}</div>
      <div class="calc-steps">{steps}</div>
      {sim_html}
    </section>"""
