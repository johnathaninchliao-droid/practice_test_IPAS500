# -*- coding: utf-8 -*-
"""Build docs/course-sources/ (林軒田、李宏毅課程筆記) for the IPAS500 study site.

Sources (local, read-only):
- 林軒田 16 篇《機器學習基石》與 16 篇《機器學習技法》課程講義：外部連結至
  林軒田教授官方 MOOC 課程網站 https://www.csie.ntu.edu.tw/~htlin/mooc/
  （本站不另儲存 PDF 副本）
- 林軒田《機器學習基石》GitBook 筆記 Markdown（來源：
  johnathaninchliao-droid/lin_machine-learning-foundations，原著
  captainvincent/machine-learning-foundations，CC BY-NC-SA 4.0）
- 李宏毅「機器學習 2021 Spring」課程筆記 HTML（來源：
  johnathaninchliao-droid/ML-2021-notes，原始整理 chsiang426/ML-2021-notes）
  PNG 圖片在建置時轉為 WebP 以減少體積。

Usage (from repository root):
  python src/build_course_sources.py
  python src/build_course_sources.py --out docs/course-sources
"""
import argparse
import html
import os
import re
import shutil
import sys
import io
from urllib.parse import quote

import mistune
from opencc import OpenCC
from PIL import Image

LIN_MOOC_BASE = 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/'
LIN_MOOC_PAGE = 'https://www.csie.ntu.edu.tw/~htlin/mooc/'

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CC = OpenCC('s2tw')
MD = mistune.create_markdown(escape=False, plugins=['table', 'strikethrough'])

LIN_FOUND_TITLES = [
    ('01-The-Learning-Problem.pdf', '01 The Learning Problem'),
    ('02-Learning-to-Answer-Yes-No.pdf', '02 Learning to Answer Yes/No'),
    ('03-Types-of-Learning.pdf', '03 Types of Learning'),
    ('04-Feasibility-of-Learning.pdf', '04 Feasibility of Learning'),
    ('05-Training-versus-Testing.pdf', '05 Training versus Testing'),
    ('06-Theory-of-Generalization.pdf', '06 Theory of Generalization'),
    ('07-The-VC-Dimension.pdf', '07 The VC Dimension'),
    ('08-Noise-and-Error.pdf', '08 Noise and Error'),
    ('09-Linear-Regression.pdf', '09 Linear Regression'),
    ('10-Logistic-Regression.pdf', '10 Logistic Regression'),
    ('11-Linear-Models-for-Classification.pdf', '11 Linear Models for Classification'),
    ('12-Nonlinear-Transformation.pdf', '12 Nonlinear Transformation'),
    ('13-Hazard-of-Overfitting.pdf', '13 Hazard of Overfitting'),
    ('14-Regularization.pdf', '14 Regularization'),
    ('15-Validation.pdf', '15 Validation'),
    ('16-Three-Learning-Principles.pdf', '16 Three Learning Principles'),
]
LIN_TECH_TITLES = [
    ('01-Linear-Support-Vector-Machine.pdf', '01 Linear Support Vector Machine'),
    ('02-Dual-Support-Vector-Machine.pdf', '02 Dual Support Vector Machine'),
    ('03-Kernel-Support-Vector-Machine.pdf', '03 Kernel Support Vector Machine'),
    ('04-Soft-Margin-Support-Vector-Machine.pdf', '04 Soft-Margin Support Vector Machine'),
    ('05-Kernel-Logistic-Regression.pdf', '05 Kernel Logistic Regression'),
    ('06-Support-Vector-Regression.pdf', '06 Support Vector Regression'),
    ('07-Blending-and-Bagging.pdf', '07 Blending and Bagging'),
    ('08-Adaptive-Boosting.pdf', '08 Adaptive Boosting'),
    ('09-Decision-Tree.pdf', '09 Decision Tree'),
    ('10-Random-Forest.pdf', '10 Random Forest'),
    ('11-Gradient-Boosted-Decision-Tree.pdf', '11 Gradient Boosted Decision Tree'),
    ('12-Neural-Network.pdf', '12 Neural Network'),
    ('13-Deep-Learning.pdf', '13 Deep Learning'),
    ('14-Radial-Basis-Function-Network.pdf', '14 Radial Basis Function Network'),
    ('15-Matrix-Factorization.pdf', '15 Matrix Factorization'),
    ('16-Finale.pdf', '16 Finale'),
]

LIN_GITBOOK_ORDER = [
    ('README.md', '寫在最前面'),
    ('CourseDesign.md', '課程設計理念'),
    ('Chap1/when_can_machine_learn.md', 'When Can Machine Learn?'),
    ('Chap1/basic_learning_model.md', 'Basic Learning Model'),
    ('Chap1/classification.md', 'Classification'),
    ('Chap2/why_can_machine_learn.md', 'Why Can Machine Learn?'),
    ('Chap2/perceptron_learning_algorithm.md', 'Perceptron Learning Algorithm'),
    ('Chap2/is_learning_feasible.md', 'Is Learning Feasible?'),
    ('Chap2/vapnik-chervonenkis_vc_bound.md', 'Vapnik-Chervonenkis (VC) bound'),
    ('Chap2/vc_dimension.md', 'VC Dimension'),
    ('Chap2/noise_and_error.md', 'Noise and Error'),
    ('Chap3/how_can_machines_learn.md', 'How Can Machines Learn?'),
    ('Chap3/linear_regression.md', 'Linear Regression'),
    ('Chap3/linear_classification_vs_linear_regression.md', 'Linear Classification vs. Linear Regression'),
    ('Chap3/logistic_regression.md', 'Logistic Regression'),
]

PAGE_HEAD = '''<!doctype html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>
:root {{ color-scheme: light; }}
* {{ box-sizing: border-box; }}
body {{ margin: 0; background: #f5f7fb; color: #1f2937; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans TC", "Microsoft JhengHei", sans-serif; line-height: 1.75; }}
main {{ width: min(920px, calc(100% - 32px)); margin: 0 auto; padding: 40px 0 64px; }}
article {{ background: #fff; border: 1px solid #e3e8f2; border-radius: 18px; padding: 28px 32px; box-shadow: 0 14px 40px rgba(32,54,100,.07); }}
h1 {{ font-size: 2rem; line-height: 1.3; margin: 0 0 14px; }}
h2 {{ margin-top: 2rem; }}
a {{ color: #1d4ed8; }}
.topnav {{ display: flex; flex-wrap: wrap; gap: 10px; margin-bottom: 18px; }}
.pill {{ display: inline-block; padding: 7px 13px; border: 1px solid #bfd0f5; border-radius: 999px; background: #fff; text-decoration: none; font-weight: 600; }}
.course-link {{ display: block; padding: 14px 18px; margin: 10px 0; border: 1px solid #dbe4f3; border-radius: 14px; background: #fff; text-decoration: none; }}
.course-link strong {{ display: block; color: #111827; }}
.course-link span {{ color: #5b6b82; font-size: .92rem; }}
table {{ border-collapse: collapse; width: 100%; }}
th, td {{ border: 1px solid #dde4ef; padding: 8px 10px; text-align: left; }}
img {{ max-width: 100%; height: auto; }}
.note {{ color: #5b6b82; font-size: .92rem; }}
footer {{ margin-top: 22px; color: #64748b; font-size: .88rem; }}
@media (max-width: 640px) {{ main {{ width: min(100% - 20px, 920px); padding-top: 18px; }} article {{ padding: 18px 16px; }} h1 {{ font-size: 1.55rem; }} }}
</style>
</head>
<body>
<main>
<div class="topnav"><a class="pill" href="../index.html">課程筆記首頁</a><a class="pill" href="../../src/index.html">回到歷屆試題首頁</a></div>
{body}
</main>
</body>
</html>
'''


def esc(s):
    return html.escape(s, quote=True)


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)


def build_lin_links(dst_dir, course_title, titles, kind):
    """List Lin's lecture slides as external links to his official MOOC site.

    No PDF copies are stored in the website repository, to keep the repository
    small and to point readers to the authoritative source.
    """
    if os.path.isdir(dst_dir):
        shutil.rmtree(dst_dir)
    os.makedirs(dst_dir, exist_ok=True)
    items = []
    for i, (fn, title) in enumerate(titles, 1):
        if kind == 'foundations':
            official = '%02d_handout.pdf' % i
        elif kind == 'techniques':
            official = '%d_handout.pdf' % (200 + i)
        else:
            raise ValueError(kind)
        url = LIN_MOOC_BASE + official
        items.append('<li><a href="%s" target="_blank" rel="noopener">%s</a></li>'
                     % (esc(url), esc(title)))
    body = ('<article><h1>%s</h1>'
            '<p class="note">共 16 篇課程講義 PDF；點選講次即另開新分頁前往林軒田教授官方 MOOC 課程網站'
            '（<a href="%s" target="_blank" rel="noopener">%s</a>）閱讀投影片，本站不另儲存 PDF 副本。'
            '依課程網站說明，投影片採 CC BY-NC 3.0 授權，圖表等素材版權屬原權利人。</p>'
            '<ol>%s</ol></article>'
            % (esc(course_title), esc(LIN_MOOC_PAGE), esc(LIN_MOOC_PAGE), '\n'.join(items)))
    write(os.path.join(dst_dir, 'index.html'),
          PAGE_HEAD.format(title=esc(course_title), body=body))


def encode_local_src(m):
    prefix, val, suffix = m.group(1), m.group(2), m.group(3)
    if re.match(r'^[a-zA-Z]+://', val) or val.startswith('data:') or val.startswith('#'):
        return m.group(0)
    parts = val.split('/')
    return prefix + '/'.join(quote(p) for p in parts) + suffix


def build_lin_gitbook(src_dir, dst_dir):
    if not os.path.isdir(src_dir):
        raise SystemExit('missing Lin GitBook source folder: ' + src_dir)
    if os.path.isdir(dst_dir):
        shutil.rmtree(dst_dir)
    os.makedirs(dst_dir, exist_ok=True)
    # Copy images and other non-markdown assets with chapter folders.
    for dp, dns, fns in os.walk(src_dir):
        if '.git' in dp.split(os.sep):
            continue
        rel_dir = os.path.relpath(dp, src_dir)
        if rel_dir == '.':
            rel_dir = ''
        for fn in fns:
            if fn.endswith('.md'):
                continue
            s = os.path.join(dp, fn)
            d = os.path.join(dst_dir, rel_dir, fn)
            os.makedirs(os.path.dirname(d), exist_ok=True)
            shutil.copyfile(s, d)

    pages = []
    for md_rel, label in LIN_GITBOOK_ORDER:
        s = os.path.join(src_dir, md_rel)
        if not os.path.isfile(s):
            continue
        md_text = CC.convert(open(s, encoding='utf-8').read())
        html_body = MD(md_text)
        html_body = re.sub(r'(src=")([^"]+)(")', encode_local_src, html_body)
        html_body = re.sub(r'(href=")([^"]+)(")', encode_local_src, html_body)
        html_rel = md_rel[:-3] + '.html'
        pages.append((md_rel, html_rel, label))

    nav_by_rel = {}
    for i, (md_rel, html_rel, label) in enumerate(pages):
        prev_link = ''
        next_link = ''
        if i > 0:
            prev_html = pages[i - 1][1]
            prev_link = '<a class="pill" href="%s">← 上一頁：%s</a>' % (
                quote(prev_html), esc(pages[i - 1][2]))
        if i + 1 < len(pages):
            next_html = pages[i + 1][1]
            next_link = '<a class="pill" href="%s">下一頁：%s →</a>' % (
                quote(next_html), esc(pages[i + 1][2]))
        nav_by_rel[html_rel] = (prev_link, next_link)

    for md_rel, html_rel, label in pages:
        md_text = CC.convert(open(os.path.join(src_dir, md_rel), encoding='utf-8').read())
        html_body = MD(md_text)
        html_body = re.sub(r'(src=")([^"]+)(")', encode_local_src, html_body)
        html_body = re.sub(r'(href=")([^"]+)(")', encode_local_src, html_body)
        prev_link, next_link = nav_by_rel[html_rel]
        body = ('<article><h1>%s</h1>%s'
                '<div class="note">林軒田《機器學習基石》GitBook 筆記（CC BY-NC-SA 4.0；'
                '原著 captainvincent/machine-learning-foundations）。</div>'
                '<div class="topnav" style="margin-top:18px">%s%s</div></article>'
                % (esc(label), html_body, prev_link, next_link))
        write(os.path.join(dst_dir, html_rel),
              PAGE_HEAD.format(title=esc(label + '｜林軒田 機器學習基石'), body=body))

    # Index page / TOC
    sections = []
    current_group = None
    for md_rel, html_rel, label in pages:
        if md_rel in ('README.md', 'CourseDesign.md'):
            group = '前言'
        else:
            group = md_rel.split('/')[0]
        if group != current_group:
            if current_group is not None:
                sections.append('</ul>')
            sections.append('<h2>%s</h2><ul>' % esc({
                '前言': '前言',
                'Chap1': 'Chap1｜When Can Machine Learn?',
                'Chap2': 'Chap2｜Why Can Machine Learn?',
                'Chap3': 'Chap3｜How Can Machines Learn?',
            }.get(group, group)))
            current_group = group
        sections.append('<li><a href="%s">%s</a></li>' % (quote(html_rel), esc(label)))
    if current_group is not None:
        sections.append('</ul>')
    body = ('<article><h1>林軒田《機器學習基石》GitBook 筆記</h1>'
            '<p class="note">台大林軒田教授 Coursera 課程「機器學習基石」的學習筆記，'
            '由 captainvincent 整理、以 CC BY-NC-SA 4.0 授權；本站收錄使用者 GitHub 儲藏庫 '
            '<code>johnathaninchliao-droid/lin_machine-learning-foundations</code> 的版本，'
            '內文與頁面名稱統一以正體中文呈現。</p>'
            '%s</article>' % '\n'.join(sections))
    write(os.path.join(dst_dir, 'index.html'),
          PAGE_HEAD.format(title='林軒田《機器學習基石》GitBook 筆記', body=body))


def convert_pngs_to_webp(root, quality=90):
    """Convert PNG images under root to WebP in place and update HTML refs."""
    n = 0
    before = after = 0
    for dp, dns, fns in os.walk(root):
        for fn in sorted(fns):
            if not fn.lower().endswith('.png'):
                continue
            p = os.path.join(dp, fn)
            out = p[:-4] + '.webp'
            im = Image.open(p)
            if im.mode not in ('RGB', 'RGBA'):
                im = im.convert('RGBA')
            im.save(out, 'WEBP', quality=quality, method=6)
            before += os.path.getsize(p)
            after += os.path.getsize(out)
            im.close()
            os.remove(p)
            n += 1
    if n:
        for dp, dns, fns in os.walk(root):
            for fn in fns:
                if not fn.lower().endswith(('.html', '.htm')):
                    continue
                p = os.path.join(dp, fn)
                t = open(p, encoding='utf-8').read()
                if '.png' in t:
                    t = t.replace('.png"', '.webp"').replace(".png'", ".webp'")
                    with open(p, 'w', encoding='utf-8', newline='\n') as f:
                        f.write(t)
    return n, before, after


def build_li(src_dir, dst_dir):
    if not os.path.isdir(src_dir):
        raise SystemExit('missing Li Hung-Yi notes source folder: ' + src_dir)
    if os.path.isdir(dst_dir):
        shutil.rmtree(dst_dir)
    shutil.copytree(src_dir, dst_dir)
    n, before, after = convert_pngs_to_webp(dst_dir)
    if n:
        print('converted %d PNG -> WebP: %.2f -> %.2f MiB' % (n, before / 1048576, after / 1048576))
    # Add a small navigation banner on every top-level HTML page (index + chapter pages).
    def add_banner(rel_home, rel_exam):
        return ('<div class="course-sources-banner" style="max-width:960px;margin:18px auto 0;'
                'padding:0 24px;font-size:14px;"><a href="%s" style="color:#1d4ed8;font-weight:600;">'
                '← 課程筆記首頁</a>　<a href="%s" style="color:#1d4ed8;font-weight:600;">'
                '回到歷屆試題首頁</a></div>\n' % (rel_home, rel_exam))
    idx = os.path.join(dst_dir, 'index.html')
    if os.path.isfile(idx):
        t = open(idx, encoding='utf-8').read()
        if 'course-sources-index-banner' not in t and 'course-sources-banner' not in t:
            t = t.replace('<body>', '<body>\n' + add_banner('../index.html', '../../src/index.html'), 1)
            with open(idx, 'w', encoding='utf-8', newline='\n') as f:
                f.write(t)
    for name in sorted(os.listdir(dst_dir)):
        chd = os.path.join(dst_dir, name)
        if not os.path.isdir(chd):
            continue
        ch_html = os.path.join(chd, name + '.html')
        if not os.path.isfile(ch_html):
            continue
        t = open(ch_html, encoding='utf-8').read()
        if 'course-sources-banner' in t:
            continue
        t = t.replace('<body>', '<body>\n' + add_banner('../../index.html', '../../../src/index.html'), 1)
        with open(ch_html, 'w', encoding='utf-8', newline='\n') as f:
            f.write(t)


def build_top_index(dst_root):
    body = '''
<article>
<h1>課程筆記</h1>
<p class="note">本站整理的機器學習課程筆記，供搭配 IPAS AI 應用規劃師歷屆試題詳解閱讀。
林軒田、李宏毅兩位老師為第一科出題老師；本站僅於第一科題目的來源列以兩位老師的課程教材作為出處對照，第二科不列課程來源列。
用於各題來源列時，均標示為「已列入對照：課程筆記與講義（2026-12-26）」，表示題目概念可對應到課程章節，不代表官方答案或整題內容源自課程。</p>
<h2>林軒田（台大）</h2>
<a class="course-link" href="lin-hsuan-tien-foundations/index.html"><strong>《機器學習基石》課程講義 PDF（16 篇，官方外部連結）</strong><span>The Learning Problem ～ Three Learning Principles</span></a>
<a class="course-link" href="lin-hsuan-tien-techniques/index.html"><strong>《機器學習技法》課程講義 PDF（16 篇，官方外部連結）</strong><span>Linear SVM ～ Finale</span></a>
<a class="course-link" href="lin-hsuan-tien-gitbook/index.html"><strong>《機器學習基石》GitBook 筆記（網頁版）</strong><span>CC BY-NC-SA 4.0；原著 captainvincent/machine-learning-foundations</span></a>
<h2>李宏毅（台大）</h2>
<a class="course-link" href="li-hung-yi-ml2021/index.html"><strong>「機器學習 2021 Spring」課程筆記（17 章網頁版）</strong><span>01 機器學習基本概念簡介 ～ 15 Meta Learning；原始整理 chsiang426/ML-2021-notes</span></a>
<h2>來源與授權說明</h2>
<ul>
<li>林軒田《機器學習基石》《機器學習技法》課程講義 PDF：外部連結至林軒田教授官方 MOOC 課程網站 <a href="https://www.csie.ntu.edu.tw/~htlin/mooc/">https://www.csie.ntu.edu.tw/~htlin/mooc/</a>，本站不另儲存 PDF 副本。依課程網站說明，投影片採 CC BY-NC 3.0 授權，圖表等素材版權屬原權利人。</li>
<li>林軒田《機器學習基石》GitBook 筆記：取自 <code>johnathaninchliao-droid/lin_machine-learning-foundations</code>，原著 <code>captainvincent/machine-learning-foundations</code>，採 CC BY-NC-SA 4.0 授權。</li>
<li>李宏毅「機器學習 2021 Spring」課程筆記：取自使用者 GitHub 儲藏庫 <code>johnathaninchliao-droid/ML-2021-notes</code>，原始整理為 <code>chsiang426/ML-2021-notes</code>；課程網站 <a href="https://speech.ee.ntu.edu.tw/~hylee/ml/2021-spring.php">https://speech.ee.ntu.edu.tw/~hylee/ml/2021-spring.php</a>。站內章節頁面之 PNG 圖片已轉為 WebP 以減少體積。</li>
<li>本站僅作學習對照用途；不同課程之章節取捨各異，未列於來源列之題目不一定沒有相關概念，只是未逐題列入對照。</li>
</ul>
</article>'''
    page = PAGE_HEAD.format(title='課程筆記｜AI 應用規劃師歷屆試題', body=body)
    page = page.replace(
        '<div class="topnav"><a class="pill" href="../index.html">課程筆記首頁</a>'
        '<a class="pill" href="../../src/index.html">回到歷屆試題首頁</a></div>',
        '<div class="topnav"><a class="pill" href="../src/index.html">回到歷屆試題首頁</a></div>')
    write(os.path.join(dst_root, 'index.html'), page)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=os.path.join(ROOT, 'docs', 'course-sources'))
    ap.add_argument('--lin-gitbook-src',
                    default=os.environ.get('LIN_GITBOOK_SRC', r'C:\Users\User\AppData\Local\Temp\opencode\lin_notes'))
    ap.add_argument('--li-src',
                    default=os.environ.get('LI_SRC', r'C:\Users\User\Desktop\李宏毅\ML-2021-notes-1\docs'))
    args = ap.parse_args()
    out = os.path.abspath(args.out)
    os.makedirs(out, exist_ok=True)
    build_lin_links(os.path.join(out, 'lin-hsuan-tien-foundations'),
                    '林軒田《機器學習基石》課程講義 PDF', LIN_FOUND_TITLES, 'foundations')
    build_lin_links(os.path.join(out, 'lin-hsuan-tien-techniques'),
                    '林軒田《機器學習技法》課程講義 PDF', LIN_TECH_TITLES, 'techniques')
    build_lin_gitbook(args.lin_gitbook_src, os.path.join(out, 'lin-hsuan-tien-gitbook'))
    build_li(args.li_src, os.path.join(out, 'li-hung-yi-ml2021'))
    build_top_index(out)
    print('built course-sources at', out)


if __name__ == '__main__':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    main()
