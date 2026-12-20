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


def make_epub(opf_content):
    archive = io.BytesIO()
    with zipfile.ZipFile(archive, "w") as zf:
        zf.writestr("META-INF/container.xml", CONTAINER)
        zf.writestr("OEBPS/package.opf", opf_content)
    archive.seek(0)
    return archive


def test_package_document_without_root_raises_epub_exception():
    # A package document with no XML root (e.g. obfuscated content) used to
    # crash with AttributeError on None.get in _load_metadata.
    with pytest.raises(EpubException, match="package document"):
        epub.read_epub(make_epub(b"not xml at all"))
