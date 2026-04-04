import markdown
from weasyprint import HTML
import sys
import os
import re

def extract_toc(md_content, lang='en'):
    """Extract headings from markdown to build a TOC."""
    lines = md_content.split('\n')
    toc_entries = []
    chapter_num = 0
    
    for line in lines:
        line = line.strip()
        if line.startswith('# ') and not line.startswith('## '):
            title = line[2:].strip()
            # Skip the book title itself and subtitle
            if title in ['The Art of a Life Well Lived', '美好生活的艺术']:
                continue
            slug = re.sub(r'[^a-zA-Z0-9\u4e00-\u9fff]+', '-', title).strip('-').lower()
            toc_entries.append({
                'level': 1,
                'title': title,
                'slug': slug,
                'num': chapter_num
            })
            chapter_num += 1
    
    return toc_entries

def build_toc_html(toc_entries, lang='en'):
    """Build a beautiful TOC page."""
    if lang == 'zh':
        toc_title = "目 录"
    else:
        toc_title = "Table of Contents"
    
    html = f'<div class="toc-page"><h1 class="toc-title">{toc_title}</h1>\n<div class="toc-list">\n'
    
    for entry in toc_entries:
        html += f'<div class="toc-entry level-{entry["level"]}">'
        html += f'<span class="toc-text">{entry["title"]}</span>'
        html += f'</div>\n'
    
    html += '</div></div>\n'
    return html

def md_to_pdf(md_path, pdf_path, lang='en'):
    with open(md_path, 'r', encoding='utf-8') as f:
        md_content = f.read()
    
    # Extract TOC
    toc_entries = extract_toc(md_content, lang)
    toc_html = build_toc_html(toc_entries, lang)
    
    # Convert markdown to HTML
    html_body = markdown.markdown(md_content, extensions=['extra', 'smarty', 'toc'])
    
    if lang == 'zh':
        font_family = "'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', 'Noto Sans CJK SC', sans-serif"
        title_text = "美好生活的艺术"
        subtitle_text = "幸福与成功的完整指南"
    else:
        font_family = "'Georgia', 'Times New Roman', 'Garamond', serif"
        title_text = "The Art of a Life Well Lived"
        subtitle_text = "A Complete Guide to Happiness and Success"
    
    # Build the cover page separately
    cover_html = f"""
    <div class="cover-page">
        <div class="cover-decoration-top"></div>
        <div class="cover-content">
            <h1 class="cover-title">{title_text}</h1>
            <div class="cover-line"></div>
            <h2 class="cover-subtitle">{subtitle_text}</h2>
        </div>
        <div class="cover-decoration-bottom"></div>
    </div>
    """
    
    # Remove the first h1 + h2 (title/subtitle) from body since we have cover
    # Remove everything before the first <hr> or <h1>Preface/前言
    html_body = re.sub(
        r'^.*?(<h1>(Preface|前言))',
        r'\1',
        html_body,
        count=1,
        flags=re.DOTALL
    )
    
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
    @bottom-center {{
        content: none;
    }}
}}
@page cover {{
    margin: 0;
    @bottom-center {{
        content: none;
    }}
}}
@page toc {{
    @bottom-center {{
        content: none;
    }}
}}

/* ==================== COVER PAGE ==================== */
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
    top: 0;
    left: 0;
    right: 0;
    height: 8px;
    background: linear-gradient(90deg, #e2b04a, #c8963e, #e2b04a);
}}
.cover-decoration-bottom {{
    position: absolute;
    bottom: 0;
    left: 0;
    right: 0;
    height: 8px;
    background: linear-gradient(90deg, #e2b04a, #c8963e, #e2b04a);
}}
.cover-content {{
    padding: 0 3cm;
}}
.cover-title {{
    font-family: {font_family};
    font-size: 36pt;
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
    font-size: 16pt;
    font-weight: normal;
    color: #c8b88a;
    margin: 0;
    letter-spacing: 3pt;
    text-transform: uppercase;
    text-align: center;
}}

/* ==================== TOC PAGE ==================== */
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
    font-weight: normal;
}}

/* ==================== BODY ==================== */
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

if __name__ == '__main__':
    base = os.path.dirname(os.path.abspath(__file__))
    
    if len(sys.argv) > 1 and sys.argv[1] == 'zh':
        md_path = os.path.join(base, '..', 'src', 'zh', 'full_zh.md')
        pdf_path = os.path.join(base, '..', 'The_Art_of_a_Life_Well_Lived_ZH.pdf')
        md_to_pdf(md_path, pdf_path, lang='zh')
    elif len(sys.argv) > 1 and sys.argv[1] == 'both':
        md_path = os.path.join(base, '..', 'src', 'en', 'full_en.md')
        pdf_path = os.path.join(base, '..', 'The_Art_of_a_Life_Well_Lived_EN.pdf')
        md_to_pdf(md_path, pdf_path, lang='en')
        md_path = os.path.join(base, '..', 'src', 'zh', 'full_zh.md')
        pdf_path = os.path.join(base, '..', 'The_Art_of_a_Life_Well_Lived_ZH.pdf')
        md_to_pdf(md_path, pdf_path, lang='zh')
    else:
        md_path = os.path.join(base, '..', 'src', 'en', 'full_en.md')
        pdf_path = os.path.join(base, '..', 'The_Art_of_a_Life_Well_Lived_EN.pdf')
        md_to_pdf(md_path, pdf_path, lang='en')
