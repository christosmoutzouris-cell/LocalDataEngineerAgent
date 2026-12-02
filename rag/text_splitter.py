def split_text(
    text: str,
    chunk_size: int = 500,
    chunk_overlap: int = 50
) -> list[str]:
    """
    Split text into overlapping character-based chunks.

    chunk_size: Maximum number of characters per chunk.
    chunk_overlap: Number of characters shared between chunks.
    """

    # Validate the input text.
    if not isinstance(text, str):
        raise TypeError("Text must be a string.")

    # Reject empty text.
    if not text.strip():
        return []

    # Validate chunk size.
    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero.")

    # Validate overlap.
    if chunk_overlap < 0:
        raise ValueError("chunk_overlap cannot be negative.")

    # Overlap must be smaller than the chunk size.
    if chunk_overlap >= chunk_size:
        raise ValueError(
            "chunk_overlap must be smaller than chunk_size."
        )

    # Calculate how far to move forward after each chunk.
    step = chunk_size - chunk_overlap

    # Initialize the resulting chunks.
    chunks = []

    # Start reading from the beginning of the text.
    start = 0

    # Continue until we reach the end of the text.
    while start < len(text):

        # Calculate the ending position.
        end = start + chunk_size

        # Extract the current chunk.
        chunk = text[start:end]

        # Remove unnecessary whitespace around the chunk.
        chunk = chunk.strip()

        # Keep non-empty chunks.
        if chunk:
            chunks.append(chunk)

        # Move forward while preserving the overlap.
        start += step

    # Return all generated chunks.
    return chunks