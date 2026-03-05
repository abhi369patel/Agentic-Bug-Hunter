def explanation_agent(context: str, diff_obj: dict, docs: list):
    buggy = diff_obj.get("buggy_line", "").strip()
    correct = diff_obj.get("correct_line", "").strip()

    # Base explanation from diff
    if correct:
        exp = f"Buggy line differs from expected correct usage. Replace `{buggy}` with `{correct}`."
    else:
        exp = f"Bug likely in this line: `{buggy}`."

    # Add documentation hint if available
    if docs:
        top_doc = docs[0].get("text", "")
        top_doc = top_doc.strip().replace("\n", " ")
        if len(top_doc) > 220:
            top_doc = top_doc[:220] + "..."

        exp += f" Documentation hint: {top_doc}"

    return exp
