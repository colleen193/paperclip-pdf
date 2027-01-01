from pypdf import PdfReader, PdfWriter

from merger import merge_pdfs


def create_pdf(path, num_pages, width=612):
    """Create a temporary PDF with the specified number of pages."""
    writer = PdfWriter()

    for _ in range(num_pages):
        writer.add_blank_page(width=width, height=792)

    writer.write(path)
    writer.close()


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