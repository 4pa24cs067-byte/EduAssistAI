def split_into_chunks(pages, chunk_size=800, overlap=150):
    """Splits each page's text into overlapping chunks, remembering the page number."""
    chunks = []
    for page in pages:
        text = " ".join(page["text"].split())  # clean extra spaces and line breaks
        start = 0
        while start < len(text):
            end = min(start + chunk_size, len(text))
            if end < len(text):
                # try to end at a space so words are not cut in half
                space = text.rfind(" ", start, end)
                if space > start + chunk_size // 2:
                    end = space
            chunk_text = text[start:end].strip()
            if chunk_text:
                chunks.append({"page": page["page"], "text": chunk_text})
            if end >= len(text):
                break
            start = max(end - overlap, start + 1)
    return chunks