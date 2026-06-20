from typing import Optional

import pandas as pd

SEGMENTS = {
    "לא חזר": {"statuses": ["הושלם"], "min_months": 6},
    "ייעוץ פתוח": {"statuses": ["ייעוץ בלבד"], "min_months": 3},
    "טיפול המשך": {"statuses": ["טיפול נפתח"], "min_months": 3},
}


def _classify(row) -> Optional[str]:
    status = str(row.get("סטטוס טיפול", "") or "").strip()
    months = row.get("months_since_visit")

    if pd.isna(months):
        return None

    for segment, rules in SEGMENTS.items():
        if status in rules["statuses"] and months >= rules["min_months"]:
            return segment

    return None


def segment_patients(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["segment"] = df.apply(_classify, axis=1)
    return df[df["segment"].notna()].reset_index(drop=True)


def get_summary(df: pd.DataFrame) -> dict:
    summary = {}
    for segment in SEGMENTS:
        seg_df = df[df["segment"] == segment]
        balance_col = "יתרה לתשלום"
        total = 0
        if balance_col in seg_df.columns:
            total = pd.to_numeric(seg_df[balance_col], errors="coerce").fillna(0).sum()
        summary[segment] = {
            "count": len(seg_df),
            "potential": int(total),
        }
    return summary
