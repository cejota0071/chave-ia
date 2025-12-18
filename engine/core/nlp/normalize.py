import re

def normalize_text(text: str, lang: str) -> str:
    t = text.lower().strip()
    t = re.sub(r"\s+", " ", t)
    return t
