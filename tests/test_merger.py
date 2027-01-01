from io import BytesIO

import pytest
from pypdf import PdfReader, PdfWriter

from merger import merge_pdfs, merge_pdf_bytes

def create_pdf(path, num_pages, width=612):
    """Create a temporary PDF with the specified number of pages."""
    writer = PdfWriter()

    for _ in range(num_pages):
        writer.add_blank_page(width=width, height=792)

    writer.write(path)
    writer.close()

def create_pdf_bytes(num_pages, width=612):
    """Create a PDF in memory and return its contents as bytes."""
    writer = PdfWriter()

    for _ in range(num_pages):
        writer.add_blank_page(width=width, height=792)

    output = BytesIO()
    writer.write(output)
    writer.close()

    return output.getvalue()

def test_merge_two_pdfs(tmp_path):
    first = tmp_path / "first.pdf"
    second = tmp_path / "second.pdf"
    output = tmp_path / "merged.pdf"

    create_pdf(first, 2)
    create_pdf(second, 3)

    merge_pdfs([first, second], output)

    reader = PdfReader(output)

    assert output.exists()
    assert len(reader.pages) == 5

def test_merge_multiple_pdfs(tmp_path):
    first = tmp_path / "first.pdf"
    second = tmp_path / "second.pdf"
    third = tmp_path / "third.pdf"
    output = tmp_path / "merged.pdf"

    create_pdf(first, 2)
    create_pdf(second, 3)
    create_pdf(third, 4)

    merge_pdfs([first, second, third], output)

    reader = PdfReader(output)

    assert len(reader.pages) == 9

def test_preserve_page_order(tmp_path):
    first = tmp_path / "first.pdf"
    second = tmp_path / "second.pdf"
    output = tmp_path / "merged.pdf"

    create_pdf(first, 1, width=400)
    create_pdf(second, 1, width=600)

    merge_pdfs([second, first], output)

    reader = PdfReader(output)

    assert reader.pages[0].mediabox.width == 600
    assert reader.pages[1].mediabox.width == 400

def test_preserve_original_files(tmp_path):
    first = tmp_path / "first.pdf"
    second = tmp_path / "second.pdf"
    output = tmp_path / "merged.pdf"

    create_pdf(first, 2)
    create_pdf(second, 3)

    original_first = first.read_bytes()
    original_second = second.read_bytes()

    merge_pdfs([first, second], output)

    assert first.read_bytes() == original_first
    assert second.read_bytes() == original_second

def test_empty_input(tmp_path):
    output = tmp_path / "merged.pdf"

    with pytest.raises(ValueError, match="At least two PDF files"):
        merge_pdfs([], output)

    assert not output.exists()


def test_single_input(tmp_path):
    first = tmp_path / "first.pdf"
    output = tmp_path / "merged.pdf"

    create_pdf(first, 2)

    with pytest.raises(ValueError, match="At least two PDF files"):
        merge_pdfs([first], output)

    assert not output.exists()


def test_missing_file(tmp_path):
    first = tmp_path / "first.pdf"
    missing = tmp_path / "missing.pdf"
    output = tmp_path / "merged.pdf"

    create_pdf(first, 2)

    with pytest.raises(FileNotFoundError, match="File not found"):
        merge_pdfs([first, missing], output)

    assert not output.exists()


def test_invalid_file_extension(tmp_path):
    first = tmp_path / "first.pdf"
    invalid = tmp_path / "invalid.txt"
    output = tmp_path / "merged.pdf"

    create_pdf(first, 2)
    invalid.write_text("This is a text file.")

    with pytest.raises(ValueError, match="File must be a PDF"):
        merge_pdfs([first, invalid], output)

    assert not output.exists()

def test_prevent_overwrite(tmp_path):
    first = tmp_path / "first.pdf"
    second = tmp_path / "second.pdf"

    create_pdf(first, 2)
    create_pdf(second, 3)

    original = first.read_bytes()

    with pytest.raises(ValueError, match="Output file cannot overwrite"):
        merge_pdfs([first, second], first)

    assert first.read_bytes() == original


def test_corrupted_pdf(tmp_path):
    first = tmp_path / "first.pdf"
    corrupted = tmp_path / "corrupted.pdf"
    output = tmp_path / "merged.pdf"

    create_pdf(first, 2)
    corrupted.write_text("This is not a valid PDF.")

    with pytest.raises(ValueError, match="Invalid or corrupted PDF"):
        merge_pdfs([first, corrupted], output)

    assert not output.exists()


def test_encrypted_pdf(tmp_path):
    first = tmp_path / "first.pdf"
    encrypted = tmp_path / "encrypted.pdf"
    output = tmp_path / "merged.pdf"

    create_pdf(first, 2)

    writer = PdfWriter()
    writer.add_blank_page(width=612, height=792)
    writer.encrypt("test123")
    writer.write(encrypted)
    writer.close()

    with pytest.raises(ValueError, match="Encrypted PDF not supported"):
        merge_pdfs([first, encrypted], output)

    assert not output.exists()

def test_merge_pdf_bytes():
    first = create_pdf_bytes(2)
    second = create_pdf_bytes(3)

    result = merge_pdf_bytes([first, second])

    assert isinstance(result, bytes)

    reader = PdfReader(BytesIO(result))

    assert len(reader.pages) == 5


def test_merge_multiple_pdf_bytes():
    first = create_pdf_bytes(2)
    second = create_pdf_bytes(3)
    third = create_pdf_bytes(4)

    result = merge_pdf_bytes([first, second, third])

    reader = PdfReader(BytesIO(result))

    assert len(reader.pages) == 9


def test_pdf_bytes_page_order():
    first = create_pdf_bytes(1, width=400)
    second = create_pdf_bytes(1, width=600)

    result = merge_pdf_bytes([second, first])

    reader = PdfReader(BytesIO(result))

    assert reader.pages[0].mediabox.width == 600
    assert reader.pages[1].mediabox.width == 400

def test_empty_pdf_bytes():
    with pytest.raises(ValueError, match="At least two PDF files"):
        merge_pdf_bytes([])


def test_single_pdf_bytes():
    first = create_pdf_bytes(2)

    with pytest.raises(ValueError, match="At least two PDF files"):
        merge_pdf_bytes([first])


def test_corrupted_pdf_bytes():
    first = create_pdf_bytes(2)
    corrupted = b"This is not a valid PDF."

    with pytest.raises(ValueError, match="Invalid or corrupted PDF"):
        merge_pdf_bytes([first, corrupted])


def test_encrypted_pdf_bytes():
    first = create_pdf_bytes(2)

    writer = PdfWriter()
    writer.add_blank_page(width=612, height=792)
    writer.encrypt("test123")

    output = BytesIO()
    writer.write(output)
    writer.close()

    encrypted = output.getvalue()

    with pytest.raises(ValueError, match="Encrypted PDF not supported"):
        merge_pdf_bytes([first, encrypted])