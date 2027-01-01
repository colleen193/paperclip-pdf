from io import BytesIO
from pathlib import Path

from pypdf import PdfReader, PdfWriter
from pypdf.errors import PdfReadError


def _merge_documents(documents, output):
    """Combine PDF documents and write the result to the given destination."""
    writer = PdfWriter()

    try:
        for document in documents:
            if isinstance(document, bytes):
                source = BytesIO(document)
                suffix = "."
            else:
                source = document
                suffix = f": {document}"

            try:
                reader = PdfReader(source)

                if reader.is_encrypted:
                    raise ValueError(f"Encrypted PDF not supported{suffix}")

                writer.append(reader)

            except PdfReadError as error:
                raise ValueError(
                    f"Invalid or corrupted PDF{suffix}"
                ) from error

        writer.write(output)

    finally:
        writer.close()


def merge_pdf_bytes(pdf_files):
    """Merge PDF documents in memory and return the resulting bytes."""

    if len(pdf_files) < 2:
        raise ValueError("At least two PDF files are required.")

    if not all(isinstance(data, bytes) for data in pdf_files):
        raise TypeError("All PDF inputs must be bytes.")

    output = BytesIO()
    _merge_documents(pdf_files, output)

    return output.getvalue()


def merge_pdfs(input_files, output_file):
    """Merge multiple PDF files into a single PDF in the specified order."""

    if len(input_files) < 2:
        raise ValueError("At least two PDF files are required.")

    output_path = Path(output_file)

    for file in input_files:
        path = Path(file)

        if not path.is_file():
            raise FileNotFoundError(f"File not found: {file}")

        if path.suffix.lower() != ".pdf":
            raise ValueError(f"File must be a PDF: {file}")

        if output_path.exists() and path.samefile(output_path):
            raise ValueError("Output file cannot overwrite an input file.")

    _merge_documents(input_files, output_path)

def test_invalid_pdf_bytes_type():
    first = create_pdf_bytes(2)

    with pytest.raises(TypeError, match="All PDF inputs must be bytes"):
        merge_pdf_bytes([first, "document.pdf"])