
import io
from pathlib import Path

from pypdf import PdfReader
from docx import Document


MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB
MAX_CONTEXT_LENGTH = 20000

SUPPORTED_EXTENSIONS = {
    ".txt", ".log", ".py", ".json",
    ".yaml", ".yml", ".sql", ".pdf", ".docx"
}


def extract_file_content(uploaded_file):

    if uploaded_file is None:
        return None

    filename = uploaded_file.name
    extension = Path(filename).suffix.lower()

    if extension not in SUPPORTED_EXTENSIONS:
        raise ValueError("Unsupported file format.")

    file_bytes = uploaded_file.getvalue()

    if len(file_bytes) > MAX_FILE_SIZE:
        raise ValueError("File size exceeds the 5 MB limit.")

    if not file_bytes:
        raise ValueError("The uploaded file is empty.")

    # Extract PDF text
    if extension == ".pdf":

        reader = PdfReader(io.BytesIO(file_bytes))

        if reader.is_encrypted:
            raise ValueError(
                "Password-protected PDFs are not supported."
            )

        extracted_text = "\n".join(
            page.extract_text() or ""
            for page in reader.pages
        )

    # Extract DOCX text
    elif extension == ".docx":

        document = Document(io.BytesIO(file_bytes))

        extracted_text = "\n".join(
            paragraph.text
            for paragraph in document.paragraphs
        )

        # Also extract table contents
        for table in document.tables:
            for row in table.rows:
                extracted_text += "\n" + " | ".join(
                    cell.text for cell in row.cells
                )

    # Extract text-based files and source code
    else:

        try:
            extracted_text = file_bytes.decode("utf-8-sig")

        except UnicodeDecodeError:
            raise ValueError(
                "Unable to decode this file. "
                "Please upload a UTF-8 encoded file."
            )

    extracted_text = extracted_text.strip()

    if not extracted_text:
        raise ValueError(
            "No readable text found in the uploaded file."
        )

    was_truncated = len(extracted_text) > MAX_CONTEXT_LENGTH

    extracted_text = extracted_text[:MAX_CONTEXT_LENGTH]

    return {
        "filename": filename,
        "content": extracted_text,
        "was_truncated": was_truncated
    }
