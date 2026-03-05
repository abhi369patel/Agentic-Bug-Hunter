import pandas as pd

def load_dataset(csv_path: str) -> pd.DataFrame:
    df = pd.read_csv(csv_path)

    # Normalize column names (strip spaces)
    df.columns = [c.strip() for c in df.columns]

    return df


def get_col(df, possible_names):
    """
    Returns the first matching column name from possible_names.
    """
    cols_lower = {c.lower(): c for c in df.columns}
    for name in possible_names:
        if name.lower() in cols_lower:
            return cols_lower[name.lower()]
    return None
