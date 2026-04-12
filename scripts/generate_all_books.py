#!/usr/bin/env python3
"""Generate PDFs for all 10 books in the Winning Life Book series."""

import markdown
from weasyprint import HTML
import sys
import os
import re

# Book metadata: (dir_name, en_title, zh_title, en_subtitle, zh_subtitle)
BOOKS = [
    ("book01_health",
     "AI Teaches You How to Stay Healthy & Live Long", "AI教你保持健康与长寿",
     "Evidence-Based Protocols for Living Long and Well", "基于证据的长寿与健康生活方案"),
    ("book02_learning",
     "AI Teaches You How to Learn Anything Fast", "AI教你快速学会任何东西",
     "How to Master Anything", "如何精通一切"),
    ("book03_parenting",
     "AI Teaches You How to Raise Great Kids", "AI教你培养优秀的孩子",
     "An Evidence-Based Guide to Raising Thriving Children", "基于证据的养育指南"),
    ("book04_marriage",
     "AI Teaches You How to Build Lasting Love", "AI教你经营持久的爱",
     "Marriage & Intimate Relationships", "婚姻与亲密关系"),
    ("book05_career",
     "AI Teaches You How to Win at Your Career", "AI教你赢在职场",
     "The Unwritten Rules of Professional Success", "没人告诉你的职场规则"),
    ("book06_wealth",
     "AI Teaches You How to Build Real Wealth", "AI教你积累真正的财富",
     "A Practical Guide to Financial Independence", "财务自由实用指南"),
    ("book07_psychology",
     "AI Teaches You How to Think Clearly", "AI教你清醒思考",
     "Psychology, Biases & Decision-Making", "心理学、偏见与决策"),
    ("book08_social",
     "AI Teaches You How to Master Social Skills", "AI教你掌握社交技能",
     "Understanding People & Building Connections", "理解人性与建立关系"),
    ("book09_productivity",
     "AI Teaches You How to Get More Done", "AI教你高效做事",
     "Time, Energy & Focus", "时间、精力与专注"),
    ("book10_philosophy",
     "AI Teaches You How to Live with Wisdom", "AI教你智慧地生活",
     "Philosophy & Wisdom for the Modern World", "现代世界的哲学与智慧"),
]

SERIES_LABEL_EN = "AI Teaches You How to Win at Life"
SERIES_LABEL_ZH = "AI教你赢在人生"


def extract_toc(md_content, lang='en'):
    """Extract headings from markdown to build a TOC.

    Handles books that use either # or ## for chapter headings.
    Skips the first H1 (book title) and the first H2 (subtitle).
    """
    lines = md_content.split('\n')
    toc_entries = []
    first_h1_seen = False
    first_h2_seen = False

    for line in lines:
        line = line.strip()
        if line.startswith('# ') and not line.startswith('## '):
            if not first_h1_seen:
                first_h1_seen = True
                continue  # skip book title
            title = line[2:].strip()
            slug = re.sub(r'[^a-zA-Z0-9\u4e00-\u9fff]+', '-', title).strip('-').lower()
            toc_entries.append({'level': 1, 'title': title, 'slug': slug})
        elif line.startswith('## ') and not line.startswith('### '):
            if not first_h2_seen:
                first_h2_seen = True
                continue  # skip subtitle
            title = line[3:].strip()
            slug = re.sub(r'[^a-zA-Z0-9\u4e00-\u9fff]+', '-', title).strip('-').lower()
            toc_entries.append({'level': 2, 'title': title, 'slug': slug})

    return toc_entries


def build_toc_html(toc_entries, lang='en'):
    """Build a TOC page."""
    toc_title = "目 录" if lang == 'zh' else "Table of Contents"

    html = f'<div class="toc-page"><h1 class="toc-title">{toc_title}</h1>\n<div class="toc-list">\n'
    for entry in toc_entries:
        html += f'<div class="toc-entry level-{entry["level"]}">'
        html += f'<span class="toc-text">{entry["title"]}</span>'
        html += f'</div>\n'
    html += '</div></div>\n'
    return html


def md_to_pdf(md_path, pdf_path, lang='en', title_en='', title_zh='', subtitle_en='', subtitle_zh='', book_num=0):
    with open(md_path, 'r', encoding='utf-8') as f:
        md_content = f.read()

    # Extract TOC from the actual content
    toc_entries = extract_toc(md_content, lang)
    toc_html = build_toc_html(toc_entries, lang)

    # Convert markdown to HTML
    html_body = markdown.markdown(md_content, extensions=['extra', 'smarty', 'toc', 'tables'])

    if lang == 'zh':
        font_family = "'Noto Sans CJK SC', 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', 'WenQuanYi Micro Hei', sans-serif"
        title_text = title_zh
        subtitle_text = subtitle_zh
        series_label = SERIES_LABEL_ZH
        book_label = f"第 {book_num} 册"
    else:
        font_family = "'Georgia', 'Times New Roman', 'Garamond', serif"
        title_text = title_en
        subtitle_text = subtitle_en
        series_label = SERIES_LABEL_EN
        book_label = f"Book {book_num}"

    # Remove everything up to the first real chapter heading
    # (remove the title/subtitle that we'll put on the cover)
    html_body = re.sub(
        r'^.*?(<h1>)',
        r'\1',
        html_body,
        count=1,
        flags=re.DOTALL
    )

    cover_html = f"""
    <div class="cover-page">
        <div class="cover-decoration-top"></div>
        <div class="cover-content">
            <div class="cover-series">{series_label} &mdash; {book_label}</div>
            <h1 class="cover-title">{title_text}</h1>
            <div class="cover-line"></div>
            <h2 class="cover-subtitle">{subtitle_text}</h2>
        </div>
        <div class="cover-decoration-bottom"></div>
    </div>
    """

    html_full = f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<style>
@page {{
    size: A4;
    margin: 2.5cm 2cm 2.5cm 2cm;
    @bottom-center {{
        content: counter(page);
        font-family: {font_family};
        font-size: 9pt;
        color: #999;
    }}
}}
@page :first {{
    @bottom-center {{ content: none; }}
}}
@page cover {{
    margin: 0;
    @bottom-center {{ content: none; }}
}}
@page toc {{
    @bottom-center {{ content: none; }}
}}

.cover-page {{
    page: cover;
    page-break-after: always;
    width: 210mm;
    height: 297mm;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    background: linear-gradient(160deg, #1a1a2e 0%, #16213e 40%, #0f3460 100%);
    color: white;
    text-align: center;
    position: relative;
    overflow: hidden;
}}
.cover-decoration-top {{
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 8px;
    background: linear-gradient(90deg, #e2b04a, #c8963e, #e2b04a);
}}
.cover-decoration-bottom {{
    position: absolute;
    bottom: 0; left: 0; right: 0;
    height: 8px;
    background: linear-gradient(90deg, #e2b04a, #c8963e, #e2b04a);
}}
.cover-content {{
    padding: 0 3cm;
}}
.cover-series {{
    font-family: {font_family};
    font-size: 12pt;
    color: #c8b88a;
    letter-spacing: 3pt;
    text-transform: uppercase;
    margin-bottom: 30pt;
}}
.cover-title {{
    font-family: {font_family};
    font-size: 34pt;
    font-weight: bold;
    color: #f0e6d3;
    margin: 0 0 20pt 0;
    padding: 0;
    border: none;
    page-break-before: avoid;
    letter-spacing: 2pt;
    line-height: 1.3;
    text-align: center;
}}
.cover-line {{
    width: 120pt;
    height: 2pt;
    background: #e2b04a;
    margin: 0 auto 20pt auto;
}}
.cover-subtitle {{
    font-family: {font_family};
    font-size: 15pt;
    font-weight: normal;
    color: #c8b88a;
    margin: 0;
    letter-spacing: 2pt;
    text-align: center;
}}

.toc-page {{
    page: toc;
    page-break-after: always;
    padding-top: 40pt;
}}
.toc-title {{
    font-family: {font_family};
    font-size: 24pt;
    color: #2c3e50;
    text-align: center;
    margin-bottom: 40pt;
    padding-bottom: 12pt;
    border-bottom: 2px solid #2c3e50;
    page-break-before: avoid;
    letter-spacing: 4pt;
}}
.toc-list {{
    max-width: 480pt;
    margin: 0 auto;
}}
.toc-entry {{
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    padding: 6pt 0;
    border-bottom: 1px dotted #ddd;
}}
.toc-entry.level-1 .toc-text {{
    font-family: {font_family};
    font-size: 11.5pt;
    color: #2c3e50;
    font-weight: bold;
}}
.toc-entry.level-2 {{
    padding-left: 20pt;
}}
.toc-entry.level-2 .toc-text {{
    font-family: {font_family};
    font-size: 10.5pt;
    color: #4a6274;
    font-weight: normal;
}}

body {{
    font-family: {font_family};
    font-size: 11pt;
    line-height: 1.8;
    color: #1a1a1a;
    text-align: justify;
    hyphens: auto;
}}
h1 {{
    font-size: 22pt;
    color: #2c3e50;
    margin-top: 40pt;
    margin-bottom: 20pt;
    page-break-before: always;
    border-bottom: 2px solid #2c3e50;
    padding-bottom: 10pt;
    text-align: left;
    letter-spacing: 1pt;
}}
h2 {{
    font-size: 15pt;
    color: #34495e;
    margin-top: 28pt;
    margin-bottom: 12pt;
    text-align: left;
}}
h3 {{
    font-size: 12.5pt;
    color: #4a6274;
    margin-top: 20pt;
    margin-bottom: 8pt;
    text-align: left;
}}
h4 {{
    font-size: 11.5pt;
    color: #556b7a;
    margin-top: 16pt;
    margin-bottom: 6pt;
    text-align: left;
    font-style: italic;
}}
p {{
    margin-bottom: 10pt;
    text-indent: 0;
    orphans: 3;
    widows: 3;
}}
em {{
    color: #555;
}}
blockquote {{
    border-left: 3px solid #c8963e;
    margin-left: 0;
    padding-left: 20pt;
    color: #555;
    font-style: italic;
}}
strong {{
    color: #2c3e50;
}}
ul, ol {{
    margin-bottom: 12pt;
    padding-left: 24pt;
}}
li {{
    margin-bottom: 4pt;
}}
hr {{
    border: none;
    border-top: 1px solid #ddd;
    margin: 30pt 0;
}}
table {{
    border-collapse: collapse;
    width: 100%;
    margin: 16pt 0;
    font-size: 10pt;
}}
th, td {{
    border: 1px solid #ddd;
    padding: 8pt 12pt;
    text-align: left;
}}
th {{
    background-color: #f5f5f5;
    font-weight: bold;
    color: #2c3e50;
}}
tr:nth-child(even) {{
    background-color: #fafafa;
}}
code {{
    background-color: #f5f5f5;
    padding: 2pt 4pt;
    border-radius: 3pt;
    font-size: 10pt;
}}
</style>
</head>
<body>
{cover_html}
{toc_html}
{html_body}
</body>
</html>"""

    HTML(string=html_full).write_pdf(pdf_path)
    print(f"Generated: {pdf_path}")


def main():
    base = os.path.dirname(os.path.abspath(__file__))
    repo_root = os.path.join(base, '..')
    output_dir = os.path.join(repo_root, 'output')
    os.makedirs(output_dir, exist_ok=True)

    # Determine which books to build
    if len(sys.argv) > 1 and sys.argv[1] != 'all':
        # Build specific book by number, e.g., "1" or "01"
        book_num = int(sys.argv[1])
        books_to_build = [(book_num - 1, BOOKS[book_num - 1])]
    else:
        books_to_build = list(enumerate(BOOKS))

    for idx, (dir_name, en_title, zh_title, en_sub, zh_sub) in books_to_build:
        book_num = idx + 1
        book_dir = os.path.join(repo_root, 'src', 'books', dir_name)

        en_md = os.path.join(book_dir, 'en', 'full_en.md')
        zh_md = os.path.join(book_dir, 'zh', 'full_zh.md')

        if os.path.exists(en_md):
            en_pdf = os.path.join(output_dir, f"Book{book_num:02d}_{dir_name.split('_',1)[1]}_EN.pdf")
            md_to_pdf(en_md, en_pdf, lang='en',
                      title_en=en_title, title_zh=zh_title,
                      subtitle_en=en_sub, subtitle_zh=zh_sub,
                      book_num=book_num)
        else:
            print(f"SKIP (no EN source): {en_md}")

        if os.path.exists(zh_md):
            zh_pdf = os.path.join(output_dir, f"Book{book_num:02d}_{dir_name.split('_',1)[1]}_ZH.pdf")
            md_to_pdf(zh_md, zh_pdf, lang='zh',
                      title_en=en_title, title_zh=zh_title,
                      subtitle_en=en_sub, subtitle_zh=zh_sub,
                      book_num=book_num)
        else:
            print(f"SKIP (no ZH source): {zh_md}")

    print("\n=== All done! ===")
    print(f"PDFs are in: {output_dir}")


if __name__ == '__main__':
    main()
