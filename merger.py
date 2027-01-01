from io import BytesIO
from pathlib import Path

from pypdf import PdfReader, PdfWriter
from pypdf.errors import PdfReadError

def merge_pdf_bytes(pdf_files):
    """Merge PDF documents in memory and return the resulting bytes."""

    if len(pdf_files) < 2:
        raise ValueError("At least two PDF files are required.")

    writer = PdfWriter()

    try:
        for pdf_data in pdf_files:
            try:
                reader = PdfReader(BytesIO(pdf_data))

                if reader.is_encrypted:
                    raise ValueError("Encrypted PDF not supported.")

                writer.append(reader)

            except PdfReadError as error:
                raise ValueError("Invalid or corrupted PDF.") from error

        output = BytesIO()
        writer.write(output)

        return output.getvalue()

    finally:
        writer.close()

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

    writer = PdfWriter()

    try:
        for file in input_files:
            try:
                reader = PdfReader(file)

                if reader.is_encrypted:
                    raise ValueError(f"Encrypted PDF not supported: {file}")

                writer.append(reader)

            except PdfReadError as error:
                raise ValueError(f"Invalid or corrupted PDF: {file}") from error

        with open(output_file, "wb") as output:
            writer.write(output)

    finally:
        writer.close()