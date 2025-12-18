def detect_language(text: str, hint: str | None = None) -> str:
    if hint:
        return hint.lower()
    return "pt"
