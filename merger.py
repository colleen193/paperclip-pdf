from pypdf import PdfWriter


def merge_pdfs(input_files, output_file):
    """Merge multiple PDF files into a single PDF in the specified order."""
    writer = PdfWriter()

    for file in input_files:
        writer.append(file)

    with open(output_file, "wb") as output:
        writer.write(output)

    writer.close()