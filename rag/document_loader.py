from pathlib import Path


# Define the supported document extensions.
SUPPORTED_EXTENSIONS = {".txt", ".md"}


def load_document(file_path: str | Path) -> dict:
    """
    Load a single TXT or Markdown document.

    Returns the document content together with its metadata.
    """

    # Convert the input into a Path object.
    path = Path(file_path)

    # Check whether the file exists.
    if not path.exists():
        raise FileNotFoundError(f"Document not found: {path}")

    # Ensure that the path points to a file.
    if not path.is_file():
        raise ValueError(f"Expected a file, received: {path}")

    # Validate the file extension.
    if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
        raise ValueError(
            f"Unsupported document format: {path.suffix}"
        )

    # Read the document using UTF-8 encoding.
    content = path.read_text(encoding="utf-8")

    # Reject empty documents.
    if not content.strip():
        raise ValueError(f"Document is empty: {path}")

    # Return the content and its metadata.
    return {
        "content": content,
        "metadata": {
            "source": str(path.resolve()),
            "file_name": path.name,
            "file_type": path.suffix.lower()
        }
    }


def load_documents(directory: str | Path) -> list[dict]:
    """
    Load all supported documents from a directory recursively.
    """

    # Convert the directory into a Path object.
    root = Path(directory)

    # Validate the directory.
    if not root.exists() or not root.is_dir():
        raise ValueError(f"Invalid document directory: {root}")

    # Initialize the collection of loaded documents.
    documents = []

    # Find all files recursively.
    for path in root.rglob("*"):

        # Ignore directories and unsupported file types.
        if not path.is_file():
            continue

        if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            continue

        # Load the document.
        document = load_document(path)

        # Add it to the collection.
        documents.append(document)

    # Return all loaded documents.
    return documents