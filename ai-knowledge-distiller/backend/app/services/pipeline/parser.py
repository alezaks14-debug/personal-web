"""Step 1: Parser — extract raw text from uploaded files.

Supports: pdf, txt, markdown(md), epub, docx
"""
from pathlib import Path


class ParseError(Exception):
    """Raised when a file cannot be parsed."""


def parse(filepath: str) -> str:
    """Parse a file and return its raw text content."""
    path = Path(filepath)
    suffix = path.suffix.lower()

    if not path.exists():
        raise ParseError(f"File not found: {filepath}")

    parsers = {
        ".pdf": _parse_pdf,
        ".epub": _parse_epub,
        ".docx": _parse_docx,
        ".txt": _parse_text,
        ".md": _parse_text,
        ".markdown": _parse_text,
    }

    parser = parsers.get(suffix)
    if parser is None:
        raise ParseError(f"Unsupported file type: {suffix}")

    return parser(filepath)


def _parse_pdf(filepath: str) -> str:
    try:
        from pypdf2 import PdfReader
        reader = PdfReader(filepath)
        pages = []
        for page in reader.pages:
            text = page.extract_text()
            if text:
                pages.append(text)
        return "\n\n".join(pages)
    except ImportError:
        raise ParseError("pypdf2 is not installed. Run: pip install pypdf2")


def _parse_epub(filepath: str) -> str:
    try:
        from ebooklib import epub
        from bs4 import BeautifulSoup

        book = epub.read_epub(filepath)
        chapters = []
        for item in book.get_items_of_type(9):  # ITEM_DOCUMENT
            soup = BeautifulSoup(item.get_content(), "html.parser")
            text = soup.get_text()
            if text.strip():
                chapters.append(text.strip())
        return "\n\n".join(chapters)
    except ImportError as e:
        name = str(e).split()[-1] if str(e) else "ebooklib/beautifulsoup4"
        raise ParseError(f"Missing dependency: {name}. Run: pip install ebooklib beautifulsoup4")


def _parse_docx(filepath: str) -> str:
    try:
        from docx import Document
        doc = Document(filepath)
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        return "\n\n".join(paragraphs)
    except ImportError:
        raise ParseError("python-docx is not installed. Run: pip install python-docx")


def _parse_text(filepath: str) -> str:
    path = Path(filepath)
    # Try UTF-8 first, fall back to common encodings
    encodings = ["utf-8", "gbk", "latin-1"]
    for enc in encodings:
        try:
            return path.read_text(encoding=enc)
        except (UnicodeDecodeError, UnicodeError):
            continue
    raise ParseError(f"Cannot decode file: {filepath}")
