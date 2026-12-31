from pathlib import Path

from pypdf import PdfReader, PdfWriter
from pypdf.errors import PdfReadError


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