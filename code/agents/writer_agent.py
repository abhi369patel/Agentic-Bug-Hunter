import csv
import os

def init_writer(output_path: str):
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    f = open(output_path, "w", newline="", encoding="utf-8")
    writer = csv.writer(f)
    writer.writerow(["ID", "Bug Line", "Explanation"])
    return f, writer


def write_row(writer, snippet_id, bug_line, explanation):
    writer.writerow([snippet_id, bug_line, explanation])
