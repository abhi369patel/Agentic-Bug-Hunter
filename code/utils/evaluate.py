import argparse
import pandas as pd


def split_lines(code: str):
    if pd.isna(code):
        return []
    return str(code).splitlines()


def find_true_bug_line(buggy: str, correct: str):
    buggy_lines = split_lines(buggy)
    correct_lines = split_lines(correct)

    n = max(len(buggy_lines), len(correct_lines))

    for i in range(n):
        b = buggy_lines[i].strip() if i < len(buggy_lines) else ""
        c = correct_lines[i].strip() if i < len(correct_lines) else ""
        if b != c:
            return i + 1  # 1-based
    return None


def find_col(df, possible_names):
    cols = list(df.columns)
    for name in possible_names:
        for c in cols:
            if str(c).strip().lower() == name.lower():
                return c
    return None


def main(input_csv: str, output_csv: str):
    df = pd.read_csv(input_csv)

    # ---- detect input columns ----
    id_col = find_col(df, ["id", "ID", "bug_id", "index"])
    buggy_col = find_col(df, ["Code", "buggy_code", "buggy", "buggycode", "Buggy Code"])

    correct_col = find_col(df, ["correct_code", "correct", "correctcode", "Correct Code"])

    print("\nINPUT CSV COLUMNS:", df.columns.tolist())
    print("Detected:")
    print("  id_col     =", id_col)
    print("  buggy_col  =", buggy_col)
    print("  correct_col=", correct_col)

    if not id_col or not buggy_col or not correct_col:
        raise ValueError(
            "Could not detect required columns in input CSV.\n"
            "Your CSV must contain ID + buggy_code + correct_code (or similar names)."
        )

    # ---- load predictions ----
    pred = pd.read_csv(output_csv)

    # detect output columns
    out_id_col = find_col(pred, ["ID", "id"])
    out_bugline_col = find_col(pred, ["Bug Line", "bug_line", "BugLine"])

    print("\nOUTPUT CSV COLUMNS:", pred.columns.tolist())
    print("Detected:")
    print("  out_id_col      =", out_id_col)
    print("  out_bugline_col =", out_bugline_col)

    if not out_id_col or not out_bugline_col:
        raise ValueError(
            "output.csv must contain columns like: ID, Bug Line"
        )

    pred_map = dict(zip(pred[out_id_col], pred[out_bugline_col]))

    total = 0
    correct = 0
    wrong_rows = []

    for _, row in df.iterrows():
        _id = row[id_col]
        buggy = row[buggy_col]
        correct_code = row[correct_col]

        true_line = find_true_bug_line(buggy, correct_code)
        pred_line = pred_map.get(_id, None)

        if true_line is None:
            continue

        if pred_line is None:
            total += 1
            wrong_rows.append((_id, true_line, None))
            continue

        total += 1
        try:
            if int(pred_line) == int(true_line):
                correct += 1
            else:
                wrong_rows.append((_id, true_line, pred_line))
        except Exception:
            wrong_rows.append((_id, true_line, pred_line))

    acc = (correct / total) * 100 if total > 0 else 0.0

    print("\n==============================")
    print("BUG LINE ACCURACY REPORT")
    print("==============================")
    print(f"Total evaluated: {total}")
    print(f"Correct: {correct}")
    print(f"Accuracy: {acc:.2f}%")

    if wrong_rows:
        print("\nSome wrong predictions (ID, True, Pred):")
        for x in wrong_rows[:15]:
            print(x)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    main(args.input, args.output)
