from importlib.metadata import distribution
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED


def build_python():
    """Package the PDF merger and pypdf for browser use."""

    root = Path(__file__).resolve().parent.parent
    output = root / "frontend" / "public" / "python.zip"
    output.parent.mkdir(parents=True, exist_ok=True)

    package = distribution("pypdf")

    with ZipFile(output, "w", ZIP_DEFLATED) as archive:
        archive.write(root / "merger.py", "merger.py")

        for file in package.files:
            if "__pycache__" in file.parts:
                continue

            if file.parts[0] == "pypdf" or file.parts[0].endswith(".dist-info"):
                archive.write(package.locate_file(file), str(file))

    print("Python package created successfully.")


if __name__ == "__main__":
    build_python()