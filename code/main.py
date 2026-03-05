import argparse
from tqdm import tqdm

from utils.io_utils import load_dataset, get_col
from agents.parser_agent import parser_agent
from utils.query_utils import build_query
from agents.mcp_agent import search_documents
from agents.writer_agent import init_writer, write_row

from agents.groq_localizer_agent import groq_localize_bug


def main(input_csv: str, output_csv: str):
    df = load_dataset(input_csv)

    # Robust column detection
    id_col = get_col(df, ["ID", "id"])
    ctx_col = get_col(df, ["Context", "context", "Description", "description"])
    code_col = get_col(df, ["Code", "code", "Incorrect Code", "Incorrect", "Buggy Code"])

    if id_col is None or code_col is None:
        raise ValueError("Dataset must contain at least ID and Code columns.")

    out_f, out_writer = init_writer(output_csv)

    for _, row in tqdm(df.iterrows(), total=len(df)):
        row_obj = {
            "id": row[id_col],
            "context": row[ctx_col] if ctx_col else "",
            "buggy_code": row[code_col],
        }

        # Parse (creates buggy_lines + code_text)
        parsed = parser_agent(row_obj)

        # Query for MCP retrieval (context + important tokens)
        query = build_query(parsed["context"], parsed["code_text"], "")

        # MCP docs retrieval
        try:
            docs = search_documents(query=query, top_k=3)
        except Exception:
            docs = []

        # Groq LLM: localize bug line + explanation
        try:
            result = groq_localize_bug(
                context=parsed["context"],
                code_text=parsed["code_text"],
                docs=docs,
                model="llama-3.1-8b-instant"
            )

            final_explanation = (
                f"{result['explanation']}\n"
                f"Fix: {result['fix']}\n"
                f"Confidence: {result['confidence']}"
            )

            bug_line = result["bug_line"]

        except Exception as e:
            # Fallback: if Groq fails for any reason
            bug_line = 1
            final_explanation = f"LLM failed: {str(e)}"

        write_row(out_writer, row_obj["id"], bug_line, final_explanation)

    out_f.close()
    print(f"Saved output to: {output_csv}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    main(args.input, args.output)
