import io
import zipfile

import pytest

from ebooklib import epub
from ebooklib.exceptions import EpubException

CONTAINER = b"""<?xml version="1.0"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
  <rootfiles>
    <rootfile full-path="OEBPS/package.opf" media-type="application/oebps-package+xml"/>
  </rootfiles>
</container>
"""

OPF = b"""<?xml version="1.0" encoding="UTF-8"?>
<package xmlns="http://www.idpf.org/2007/opf" unique-identifier="bookid" version="3.0">
  <metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
    <dc:identifier id="bookid">urn:uuid:test</dc:identifier>
    <dc:title>Test</dc:title>
    <dc:language>en</dc:language>
    <meta property="dcterms:modified">2020-01-01T00:00:00Z</meta>
  </metadata>
  <manifest>
    <item id="chap1" href="chap1.xhtml" media-type="application/xhtml+xml"/>
  </manifest>
  <spine>
    <itemref idref="chap1"/>
    <itemref/>
  </spine>
</package>
"""

CHAP = b"""<?xml version="1.0" encoding="utf-8"?>
<html xmlns="http://www.w3.org/1999/xhtml"><head><title>c1</title></head><body><p>hi</p></body></html>
"""


def make_epub():
    archive = io.BytesIO()
    with zipfile.ZipFile(archive, "w") as zf:
        zf.writestr("META-INF/container.xml", CONTAINER)
        zf.writestr("OEBPS/package.opf", OPF)
        zf.writestr("OEBPS/chap1.xhtml", CHAP)
    archive.seek(0)
    return archive


def test_spine_itemref_without_idref_raises_epub_exception():
    # #414: the None idref used to be stored in book.spine and only blew up
    # later in write_epub with a bare TypeError.
    with pytest.raises(EpubException, match="idref"):
        epub.read_epub(make_epub())
