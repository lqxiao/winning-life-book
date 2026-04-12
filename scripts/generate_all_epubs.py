#!/usr/bin/env python3
"""Generate EPUB files for all 10 books in the Winning Life Book series.

EPUB works natively on Kindle (2022+), Kobo, Apple Books, and all major e-readers.
For older Kindles, use Calibre to convert EPUB → MOBI/AZW3.
"""

import markdown
import sys
import os
import re
from ebooklib import epub

# Book metadata: (dir_name, en_title, zh_title, en_subtitle, zh_subtitle)
BOOKS = [
    ("book01_health", "The Science of Health & Longevity", "健康与长寿的科学",
     "Evidence-Based Protocols for Living Long and Well", "基于证据的长寿与健康生活方案"),
    ("book02_learning", "The Science of Learning", "学习的科学",
     "How to Master Anything", "如何精通一切"),
    ("book03_parenting", "The Art & Science of Parenting", "育儿的艺术与科学",
     "An Evidence-Based Guide to Raising Thriving Children", "基于证据的养育指南"),
    ("book04_marriage", "The Science of Love", "爱的科学",
     "Marriage & Intimate Relationships", "婚姻与亲密关系"),
    ("book05_career", "Career Strategy", "职业策略",
     "The Unwritten Rules of Professional Success", "没人告诉你的职场规则"),
    ("book06_wealth", "The Architecture of Wealth", "财富的建筑学",
     "A Practical Guide to Financial Independence", "财务自由实用指南"),
    ("book07_psychology", "Clear Thinking", "清醒思考",
     "Psychology, Biases & Decision-Making", "心理学、偏见与决策"),
    ("book08_social", "Social Intelligence", "社交智慧",
     "Understanding People & Building Connections", "理解人性与建立关系"),
    ("book09_productivity", "The Productivity System", "效率系统",
     "Time, Energy & Focus", "时间、精力与专注"),
    ("book10_philosophy", "The Examined Life", "经过审视的人生",
     "Philosophy & Wisdom for the Modern World", "现代世界的哲学与智慧"),
]

SERIES_LABEL_EN = "The Winning Life Series"
SERIES_LABEL_ZH = "赢在人生系列"

# CSS for e-reader display
EPUB_CSS = '''
body {
    font-family: serif;
    line-height: 1.6;
    margin: 5%;
    text-align: justify;
}
h1 {
    font-size: 1.6em;
    color: #2c3e50;
    margin-top: 2em;
    margin-bottom: 0.8em;
    border-bottom: 2px solid #2c3e50;
    padding-bottom: 0.4em;
    text-align: left;
    page-break-before: always;
}
h2 {
    font-size: 1.3em;
    color: #34495e;
    margin-top: 1.5em;
    margin-bottom: 0.5em;
    text-align: left;
}
h3 {
    font-size: 1.1em;
    color: #4a6274;
    margin-top: 1.2em;
    margin-bottom: 0.4em;
    text-align: left;
}
h4 {
    font-size: 1em;
    color: #556b7a;
    font-style: italic;
    margin-top: 1em;
    margin-bottom: 0.3em;
}
p {
    margin-bottom: 0.8em;
}
blockquote {
    border-left: 3px solid #c8963e;
    margin-left: 0;
    padding-left: 1em;
    color: #555;
    font-style: italic;
}
strong {
    color: #2c3e50;
}
table {
    border-collapse: collapse;
    width: 100%;
    margin: 1em 0;
    font-size: 0.9em;
}
th, td {
    border: 1px solid #ddd;
    padding: 0.5em;
    text-align: left;
}
th {
    background-color: #f5f5f5;
    font-weight: bold;
}
code {
    background-color: #f5f5f5;
    padding: 0.15em 0.3em;
    border-radius: 3px;
    font-size: 0.9em;
}
pre {
    background-color: #f5f5f5;
    padding: 1em;
    border-radius: 5px;
    overflow-x: auto;
    font-size: 0.85em;
    line-height: 1.4;
}
pre code {
    background: none;
    padding: 0;
}
ul, ol {
    margin-bottom: 0.8em;
    padding-left: 1.5em;
}
li {
    margin-bottom: 0.3em;
}
hr {
    border: none;
    border-top: 1px solid #ddd;
    margin: 2em 0;
}
em {
    color: #555;
}
'''

EPUB_CSS_ZH = '''
body {
    font-family: "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei",
                 "Noto Sans CJK SC", "WenQuanYi Micro Hei", sans-serif;
    line-height: 1.8;
    margin: 5%;
    text-align: justify;
}
h1 {
    font-size: 1.6em;
    color: #2c3e50;
    margin-top: 2em;
    margin-bottom: 0.8em;
    border-bottom: 2px solid #2c3e50;
    padding-bottom: 0.4em;
    text-align: left;
    page-break-before: always;
}
h2 {
    font-size: 1.3em;
    color: #34495e;
    margin-top: 1.5em;
    margin-bottom: 0.5em;
    text-align: left;
}
h3 {
    font-size: 1.1em;
    color: #4a6274;
    margin-top: 1.2em;
    margin-bottom: 0.4em;
    text-align: left;
}
h4 {
    font-size: 1em;
    color: #556b7a;
    font-style: italic;
    margin-top: 1em;
    margin-bottom: 0.3em;
}
p {
    margin-bottom: 0.8em;
}
blockquote {
    border-left: 3px solid #c8963e;
    margin-left: 0;
    padding-left: 1em;
    color: #555;
    font-style: italic;
}
strong {
    color: #2c3e50;
}
table {
    border-collapse: collapse;
    width: 100%;
    margin: 1em 0;
    font-size: 0.9em;
}
th, td {
    border: 1px solid #ddd;
    padding: 0.5em;
    text-align: left;
}
th {
    background-color: #f5f5f5;
    font-weight: bold;
}
code {
    background-color: #f5f5f5;
    padding: 0.15em 0.3em;
    border-radius: 3px;
    font-size: 0.9em;
}
pre {
    background-color: #f5f5f5;
    padding: 1em;
    border-radius: 5px;
    overflow-x: auto;
    font-size: 0.85em;
    line-height: 1.4;
}
pre code {
    background: none;
    padding: 0;
}
ul, ol {
    margin-bottom: 0.8em;
    padding-left: 1.5em;
}
li {
    margin-bottom: 0.3em;
}
hr {
    border: none;
    border-top: 1px solid #ddd;
    margin: 2em 0;
}
em {
    color: #555;
}
'''


def split_into_chapters(md_content):
    """Split markdown content into chapters based on H1 headings."""
    lines = md_content.split('\n')
    chapters = []
    current_chapter = {'title': '', 'content': []}
    in_content = False

    for line in lines:
        stripped = line.strip()
        if stripped.startswith('# ') and not stripped.startswith('## '):
            if in_content and current_chapter['content']:
                chapters.append(current_chapter)
            title = stripped[2:].strip()
            current_chapter = {'title': title, 'content': []}
            in_content = True
        elif in_content:
            current_chapter['content'].append(line)

    if current_chapter['content']:
        chapters.append(current_chapter)

    return chapters


def make_cover_html(title, subtitle, series_label, book_label, lang):
    """Generate an HTML cover page."""
    return f'''<div style="text-align: center; padding: 20% 10% 10% 10%;">
    <p style="font-size: 0.9em; color: #888; letter-spacing: 0.2em; text-transform: uppercase;">
        {series_label} &mdash; {book_label}
    </p>
    <h1 style="font-size: 2.2em; color: #2c3e50; margin: 1em 0 0.5em 0; border: none; page-break-before: avoid;">
        {title}
    </h1>
    <hr style="width: 30%; border-top: 2px solid #c8963e; margin: 0.5em auto;" />
    <p style="font-size: 1.1em; color: #666; margin-top: 0.5em; letter-spacing: 0.1em;">
        {subtitle}
    </p>
</div>'''


def md_to_epub(md_path, epub_path, lang='en', title_en='', title_zh='',
               subtitle_en='', subtitle_zh='', book_num=0):
    """Convert a markdown file to EPUB."""
    with open(md_path, 'r', encoding='utf-8') as f:
        md_content = f.read()

    if lang == 'zh':
        title = title_zh
        subtitle = subtitle_zh
        series_label = SERIES_LABEL_ZH
        book_label = f"第 {book_num} 册"
        css_content = EPUB_CSS_ZH
    else:
        title = title_en
        subtitle = subtitle_en
        series_label = SERIES_LABEL_EN
        book_label = f"Book {book_num}"
        css_content = EPUB_CSS

    # Create EPUB book
    book = epub.EpubBook()

    # Set metadata
    book_id = f'winning-life-book{book_num:02d}-{lang}'
    book.set_identifier(book_id)
    book.set_title(f'{title}: {subtitle}')
    book.set_language(lang if lang == 'en' else 'zh-CN')
    book.add_author('The Winning Life Series')

    # Add CSS
    style = epub.EpubItem(
        uid='style',
        file_name='style/default.css',
        media_type='text/css',
        content=css_content.encode('utf-8')
    )
    book.add_item(style)

    # Create cover page
    cover_html = make_cover_html(title, subtitle, series_label, book_label, lang)
    cover_chapter = epub.EpubHtml(
        title='Cover',
        file_name='cover.xhtml',
        lang=lang if lang == 'en' else 'zh-CN'
    )
    cover_chapter.content = cover_html.encode('utf-8')
    cover_chapter.add_item(style)
    book.add_item(cover_chapter)

    # Split content into chapters and convert each
    chapters_data = split_into_chapters(md_content)
    epub_chapters = [cover_chapter]
    toc_entries = []

    for i, ch in enumerate(chapters_data):
        chapter_md = '\n'.join(ch['content'])
        chapter_html = markdown.markdown(
            chapter_md,
            extensions=['extra', 'tables', 'toc']
        )

        # Wrap in chapter div with title
        full_html = f'<h1>{ch["title"]}</h1>\n{chapter_html}'

        epub_ch = epub.EpubHtml(
            title=ch['title'],
            file_name=f'chapter_{i:02d}.xhtml',
            lang=lang if lang == 'en' else 'zh-CN'
        )
        epub_ch.content = full_html.encode('utf-8')
        epub_ch.add_item(style)
        book.add_item(epub_ch)
        epub_chapters.append(epub_ch)

        # Skip the book title (first H1) in TOC
        if i > 0:
            toc_entries.append(epub_ch)

    # Set table of contents
    book.toc = toc_entries if toc_entries else epub_chapters[1:]

    # Add navigation files
    book.add_item(epub.EpubNcx())
    book.add_item(epub.EpubNav())

    # Set spine (reading order)
    book.spine = ['nav'] + epub_chapters

    # Write EPUB
    epub.write_epub(epub_path, book)
    print(f"Generated: {epub_path}")


def main():
    base = os.path.dirname(os.path.abspath(__file__))
    repo_root = os.path.join(base, '..')
    output_dir = os.path.join(repo_root, 'output')
    os.makedirs(output_dir, exist_ok=True)

    # Determine which books to build
    if len(sys.argv) > 1 and sys.argv[1] != 'all':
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
            en_epub = os.path.join(output_dir,
                                   f"Book{book_num:02d}_{dir_name.split('_',1)[1]}_EN.epub")
            md_to_epub(en_md, en_epub, lang='en',
                       title_en=en_title, title_zh=zh_title,
                       subtitle_en=en_sub, subtitle_zh=zh_sub,
                       book_num=book_num)
        else:
            print(f"SKIP (no EN source): {en_md}")

        if os.path.exists(zh_md):
            zh_epub = os.path.join(output_dir,
                                   f"Book{book_num:02d}_{dir_name.split('_',1)[1]}_ZH.epub")
            md_to_epub(zh_md, zh_epub, lang='zh',
                       title_en=en_title, title_zh=zh_title,
                       subtitle_en=en_sub, subtitle_zh=zh_sub,
                       book_num=book_num)
        else:
            print(f"SKIP (no ZH source): {zh_md}")

    print(f"\n=== All done! ===")
    print(f"EPUBs are in: {output_dir}")
    print(f"\nNote: Kindle (2022+) reads EPUB natively.")
    print(f"For older Kindles, convert with Calibre: ebook-convert book.epub book.mobi")


if __name__ == '__main__':
    main()
