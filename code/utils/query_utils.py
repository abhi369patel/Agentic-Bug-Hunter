import re


def extract_tokens_from_code(code_text: str, max_tokens: int = 25):
    """
    Extract useful tokens like function names, enums, and API calls.
    This helps MCP retrieval.
    """
    if not code_text:
        return []

    # Words like: vecEditMode, iClamp, readTempThresh, TA::VTT
    tokens = re.findall(r"[A-Za-z_][A-Za-z0-9_]*::[A-Za-z_][A-Za-z0-9_]*", code_text)
    tokens += re.findall(r"[A-Za-z_][A-Za-z0-9_]{2,}", code_text)

    # Remove very common junk words
    stop = {
        "int", "double", "float", "char", "void", "return",
        "if", "else", "for", "while", "switch", "case",
        "true", "false", "NULL", "nullptr",
        "include", "define", "using", "namespace",
    }

    clean = []
    for t in tokens:
        if t in stop:
            continue
        if len(t) < 3:
            continue
        clean.append(t)

    # unique but keep order
    seen = set()
    final = []
    for t in clean:
        if t not in seen:
            seen.add(t)
            final.append(t)

    return final[:max_tokens]


def build_query(context: str, code_text: str, extra: str = ""):
    """
    Build a strong retrieval query for MCP search_documents().
    """
    context = context or ""
    code_text = code_text or ""
    extra = extra or ""

    tokens = extract_tokens_from_code(code_text)

    query = (
        f"{context}\n"
        f"{extra}\n"
        f"Key API tokens: {' '.join(tokens)}\n"
        f"Goal: find correct API usage, parameter order, enum names, function names."
    ).strip()

    return query
