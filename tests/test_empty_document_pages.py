import io
import zipfile

from ebooklib import epub


def test_write_epub_with_cover_added_after_nav():
    book = epub.EpubBook()
    book.set_identifier("cover-after-nav")
    book.set_title("Cover after nav")
    book.set_language("en")

    chapter = epub.EpubHtml(file_name="chapter.xhtml", title="Chapter")
    chapter.content = '<h1>Chapter</h1><span id="page-1" epub:type="pagebreak">1</span>'
    book.add_item(chapter)
    book.add_item(epub.EpubNcx())
    book.add_item(epub.EpubNav())
    book.toc = [chapter]
    book.spine = ["nav", chapter]
    # The cover page content is generated when it is written. Adding the
    # cover after the nav item must not break writing the nav document.
    book.set_cover("cover.jpg", b"\xff\xd8\xff\xe0fakejpeg")

    output = io.BytesIO()
    assert epub.write_epub(output, book, {"raise_exceptions": True})

    with zipfile.ZipFile(output) as archive:
        names = archive.namelist()
        nav = archive.read("EPUB/nav.xhtml").decode("utf-8")
    assert "EPUB/cover.jpg" in names
    assert "EPUB/cover.xhtml" in names
    assert "chapter.xhtml#page-1" in nav
