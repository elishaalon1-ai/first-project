import pandas as pd
from datetime import datetime

COLUMN_ALIASES = {
    "שם פרטי": ["שם פרטי", "first name", "שם"],
    "שם משפחה": ["שם משפחה", "last name", "משפחה"],
    "טלפון": ["טלפון", "phone", "נייד", "סלולר"],
    "סוג טיפול": ["סוג טיפול", "טיפול", "treatment"],
    "תאריך ביקור אחרון": ["תאריך ביקור אחרון", "ביקור אחרון", "last visit", "תאריך אחרון"],
    "סטטוס טיפול": ["סטטוס טיפול", "סטטוס", "status"],
    "יתרה לתשלום": ["יתרה לתשלום", "יתרה", "balance"],
}

REQUIRED_COLUMNS = ["שם פרטי", "טלפון", "תאריך ביקור אחרון", "סטטוס טיפול"]


def load_excel(file) -> pd.DataFrame:
    df = pd.read_excel(file, engine="openpyxl")
    df.columns = df.columns.str.strip()
    return df


def map_columns(df: pd.DataFrame) -> pd.DataFrame:
    rename_map = {}
    for canonical, aliases in COLUMN_ALIASES.items():
        for alias in aliases:
            for col in df.columns:
                if col.strip().lower() == alias.strip().lower() and col not in rename_map:
                    rename_map[col] = canonical
                    break

    df = df.rename(columns=rename_map)

    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"עמודות חובה חסרות בקובץ: {', '.join(missing)}")

    for col in COLUMN_ALIASES:
        if col not in df.columns:
            df[col] = None

    return df


def calculate_months_since_visit(df: pd.DataFrame) -> pd.DataFrame:
    now = datetime.now()

    def _months(val):
        if pd.isna(val):
            return float("nan")
        try:
            dt = pd.to_datetime(val, dayfirst=True, errors="raise", format="mixed")
            delta = now - dt
            return delta.days / 30.44
        except Exception:
            return float("nan")

    df = df.copy()
    df["months_since_visit"] = df["תאריך ביקור אחרון"].apply(_months)
    return df


def read_and_prepare(file) -> pd.DataFrame:
    df = load_excel(file)
    df = map_columns(df)
    df = calculate_months_since_visit(df)
    return df
