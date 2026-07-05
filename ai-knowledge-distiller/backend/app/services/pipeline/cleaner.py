"""Step 2: Cleaner — normalize and clean parsed text."""
import re


def clean(text: str) -> str:
    """Clean and normalize text content.

    - Normalize whitespace (keep paragraph breaks)
    - Remove excessive blank lines
    - Normalize Unicode characters
    """
    if not text or not text.strip():
        return ""

    # Replace various whitespace characters with spaces
    text = re.sub(r"[\t\r\f\v]+", " ", text)

    # Collapse multiple spaces but preserve newlines
    text = re.sub(r"[ ]{2,}", " ", text)

    # Collapse excessive blank lines (3+ → 2)
    text = re.sub(r"\n{3,}", "\n\n", text)

    # Strip trailing whitespace per line
    lines = [line.rstrip() for line in text.split("\n")]
    text = "\n".join(lines)

    # Remove non-printable characters (keep common Unicode)
    text = re.sub(r"[^\x20-\x7E\u4e00-\u9fff\u3400-\u4dbf\n\u3000-\u303f\uff00-\uffef\u2000-\u206f]", "", text)

    # Strip leading/trailing whitespace
    text = text.strip()

    return text
