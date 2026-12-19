import zipfile

from ebooklib import epub

CONTAINER = """<?xml version="1.0"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
  <rootfiles>
    <rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/>
  </rootfiles>
</container>
"""

OPF_TEMPLATE = """<?xml version="1.0" encoding="utf-8"?>
<package xmlns="http://www.idpf.org/2007/opf" unique-identifier="BookID" version="2.0">
  <metadata xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:opf="http://www.idpf.org/2007/opf">
    <dc:identifier id="BookID">urn:uuid:test</dc:identifier>
    <dc:title>Title</dc:title>
    <dc:language>en</dc:language>
    <dc:description>{description}</dc:description>
  </metadata>
  <manifest>
    <item id="c1" href="c1.xhtml" media-type="application/xhtml+xml"/>
  </manifest>
  <spine><itemref idref="c1"/></spine>
</package>
"""

CHAPTER = """<?xml version="1.0" encoding="utf-8"?>
<html xmlns="http://www.w3.org/1999/xhtml"><head><title>x</title></head><body><p>hi</p></body></html>
"""


def _read_description(tmp_path, description):
    path = tmp_path / "book.epub"
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("mimetype", "application/epub+zip", compress_type=zipfile.ZIP_STORED)
        z.writestr("META-INF/container.xml", CONTAINER)
        z.writestr("OEBPS/content.opf", OPF_TEMPLATE.format(description=description))
        z.writestr("OEBPS/c1.xhtml", CHAPTER)

    book = epub.read_epub(str(path))
    values = book.get_metadata("DC", "description")
    assert len(values) == 1
    return values[0][0]


def test_description_keeps_text_of_nested_elements(tmp_path):
    # #226: only the text before the first nested element was kept
    value = _read_description(tmp_path, "A story about <b>bold</b> moves")
    assert value == "A story about bold moves"


def test_description_line_breaks_are_collapsed(tmp_path):
    # #226: line breaks in the source should not survive as "\n"
    value = _read_description(tmp_path, "First line\nsecond line")
    assert value == "First line second line"
