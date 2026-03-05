import os
import json
import re
from groq import Groq


SYSTEM_PROMPT = """
You are a strict bug localization assistant for C++ API usage.
You must find the SINGLE most likely buggy line in the given code.

Rules:
- You MUST output JSON only.
- bug_line must be an integer (1-based).
- Use retrieved docs as evidence. Do NOT hallucinate.
- If docs are empty, still guess using context and code.
Return JSON with keys:
bug_line, explanation, fix, confidence
"""


def number_code(code: str):
    lines = str(code).splitlines()
    numbered = []
    for i, line in enumerate(lines, start=1):
        numbered.append(f"{i}: {line}")
    return "\n".join(numbered), len(lines)


def groq_localize_bug(context: str, code_text: str, docs: list, model="llama-3.1-8b-instant"):
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError("GROQ_API_KEY not set")

    client = Groq(api_key=api_key)

    numbered_code, n_lines = number_code(code_text)

    docs_text = "\n\n".join(
        [f"[DOC {i+1}] {d.get('text','')}" for i, d in enumerate(docs[:3])]
    )

    user_prompt = f"""
Context:
{context}

Code (numbered):
{numbered_code}

Retrieved Docs:
{docs_text}

Task:
Return JSON with:
- bug_line (integer)
- explanation (short)
- fix (short)
- confidence ("High"|"Medium"|"Low")
"""

    resp = client.chat.completions.create(
        model=model,
        temperature=0.2,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
    )

    raw = resp.choices[0].message.content.strip()

    # Extract JSON
    match = re.search(r"\{.*\}", raw, re.DOTALL)
    if not match:
        return {
            "bug_line": 1,
            "explanation": "LLM failed to return JSON.",
            "fix": "N/A",
            "confidence": "Low",
        }

    data = json.loads(match.group(0))

    # clamp bug_line
    try:
        bug_line = int(data.get("bug_line", 1))
    except:
        bug_line = 1

    if bug_line < 1:
        bug_line = 1
    if bug_line > n_lines and n_lines > 0:
        bug_line = n_lines

    return {
        "bug_line": bug_line,
        "explanation": str(data.get("explanation", "")).strip(),
        "fix": str(data.get("fix", "")).strip(),
        "confidence": str(data.get("confidence", "Low")).strip(),
    }
