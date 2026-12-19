"""Regression tests for navigation entries without an href (issue #177)."""

import io

from ebooklib import epub
from ebooklib.reader import EpubReader
from ebooklib.toc import Link, Section

NAV = """<?xml version="1.0" encoding="utf-8"?>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops">
<head><title>toc</title></head>
<body>
<nav epub:type="toc"><ol>
<li><a href="ch1.xhtml">Chapter 1</a></li>
<li><a>Chapter 29</a></li>
<li><span>Part Two</span><ol>
<li><a>Chapter 30</a></li>
<li><a href="ch31.xhtml">Chapter 31</a></li>
</ol></li>
</ol></nav>
</body></html>"""


def test_nav_link_without_href_is_kept_as_section():
    reader = EpubReader("unused.epub")
    reader._parse_nav(NAV, "")

    toc = reader.book.toc
    assert isinstance(toc[0], Link) and toc[0].href == "ch1.xhtml"
    # An <a> without href has no target, but its title stays in the TOC.
    assert isinstance(toc[1], Section) and toc[1].title == "Chapter 29" and toc[1].href == ""

    section, children = toc[2]
    assert isinstance(section, Section) and section.title == "Part Two"
    assert isinstance(children[0], Section) and children[0].title == "Chapter 30"
    assert isinstance(children[1], Link) and children[1].href == "ch31.xhtml"


def test_section_without_href_survives_write_read_round_trip():
    book = epub.EpubBook()
    book.set_identifier("nav-no-href")
    book.set_title("No href test")
    book.set_language("en")
    chapter = epub.EpubHtml(uid="c1", file_name="ch1.xhtml", title="Chapter 1")
    chapter.content = "<p>hi</p>"
    book.add_item(chapter)
    book.add_item(epub.EpubNav())
    book.toc = [Link("ch1.xhtml", "Chapter 1"), Section("Chapter 29")]
    book.spine = ["nav", chapter]

    output = io.BytesIO()
    epub.write_epub(output, book)
    output.seek(0)
    restored = epub.read_epub(output)

    assert [type(entry) for entry in restored.toc] == [Link, Section]
    assert restored.toc[1].title == "Chapter 29"
