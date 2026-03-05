def split_code_lines(code: str):
    if code is None:
        return []

    # normalize newlines
    code = str(code).replace("\r\n", "\n").replace("\r", "\n")
    lines = code.split("\n")

    # remove trailing spaces but keep indentation
    lines = [ln.rstrip() for ln in lines]

    # remove empty lines at top/bottom only
    while lines and lines[0].strip() == "":
        lines.pop(0)
    while lines and lines[-1].strip() == "":
        lines.pop()

    return lines


def parser_agent(row_obj: dict) -> dict:
    context = row_obj.get("context") or ""
    buggy_code = row_obj.get("buggy_code") or ""

    buggy_lines = split_code_lines(buggy_code)

    # store standardized fields
    row_obj["context"] = str(context)
    row_obj["buggy_code"] = str(buggy_code)
    row_obj["buggy_lines"] = buggy_lines

    # helpful extra field
    row_obj["code_text"] = "\n".join(buggy_lines)

    return row_obj
