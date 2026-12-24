from io import BytesIO

from pypdf import PdfReader


def extract_text(data: bytes) -> str:
    reader = PdfReader(BytesIO(data))
    return "\n".join(page.extract_text() for page in reader.pages).strip()