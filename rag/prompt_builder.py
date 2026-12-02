def build_rag_prompt(
    query: str,
    retrieved_chunks: list[dict]
) -> str:
    """
    Build a prompt containing the user's question
    and the retrieved knowledge-base context.
    """

    # Validate the user's question.
    if not isinstance(query, str) or not query.strip():
        raise ValueError("Query must be a non-empty string.")

    # Initialize the context sections.
    context_sections = []

    # Process every retrieved document chunk.
    for index, chunk in enumerate(retrieved_chunks, start=1):

        # Extract the original document text.
        text = chunk["text"]

        # Extract the source filename.
        source = chunk["metadata"].get("file_name", "Unknown")

        # Build a context section for this chunk.
        section = (
            f"[Source {index}: {source}]\n"
            f"{text}"
        )

        # Add the section to the context.
        context_sections.append(section)

    # Combine all retrieved sections into one context.
    context = "\n\n".join(context_sections)

    # Construct the final RAG prompt.
    prompt = f"""
You are a knowledgeable Data Engineer and Database Architect.

Answer the user's question using the provided context.

Instructions:
- Prioritize information from the provided context.
- Do not invent facts that are not supported by the context.
- If the context does not contain sufficient information, clearly say so.
- Explain the answer clearly and professionally.
- You may use your general knowledge to explain the retrieved information,
  but distinguish it from facts explicitly present in the context.

RETRIEVED CONTEXT:
{context}

USER QUESTION:
{query}

ANSWER:
"""

    # Return the completed prompt.
    return prompt.strip()