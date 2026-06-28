# src/chunker.py

def chunk_texts(serialized_texts: list[dict], max_words: int = 150) -> list[dict]:
    """
    For football data: if the text is short (a match, a player),
    it leaves it as is. It only splits if it exceeds max_words (e.g., long summaries).
    """
    chunks = []
    for item in serialized_texts:
        words = item["text"].split()
        if len(words) <= max_words:
            chunks.append(item)   # short text: one chunk = one record
        else:
            # long text: split with overlap
            overlap = 20
            start = 0
            part = 0
            while start < len(words):
                chunk_words = words[start:start + max_words]
                chunks.append({
                    "source": item["source"] + f"_part{part}",
                    "text": " ".join(chunk_words)
                })
                start += max_words - overlap
                part += 1
    return chunks