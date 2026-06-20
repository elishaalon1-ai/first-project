import pytest
import pandas as pd
from src.segmentation import segment_patients, get_summary


def _make_df(rows):
    return pd.DataFrame(rows)


def test_segment_lo_chazar():
    df = _make_df([
        {"שם פרטי": "א", "טלפון": "050", "סטטוס טיפול": "הושלם",
         "months_since_visit": 8, "יתרה לתשלום": 0, "סוג טיפול": "ניקוי"}
    ])
    result = segment_patients(df)
    assert len(result) == 1
    assert result.iloc[0]["segment"] == "לא חזר"


def test_segment_yeutz_patuach():
    df = _make_df([
        {"שם פרטי": "ב", "טלפון": "050", "סטטוס טיפול": "ייעוץ בלבד",
         "months_since_visit": 4, "יתרה לתשלום": 0, "סוג טיפול": "ייעוץ"}
    ])
    result = segment_patients(df)
    assert result.iloc[0]["segment"] == "ייעוץ פתוח"


def test_segment_tipul_hemshech():
    df = _make_df([
        {"שם פרטי": "ג", "טלפון": "050", "סטטוס טיפול": "טיפול נפתח",
         "months_since_visit": 5, "יתרה לתשלום": 1200, "סוג טיפול": "השתלה"}
    ])
    result = segment_patients(df)
    assert result.iloc[0]["segment"] == "טיפול המשך"


def test_no_segment_recent():
    df = _make_df([
        {"שם פרטי": "ד", "טלפון": "050", "סטטוס טיפול": "הושלם",
         "months_since_visit": 2, "יתרה לתשלום": 0, "סוג טיפול": "ניקוי"}
    ])
    result = segment_patients(df)
    assert len(result) == 0


def test_no_segment_nan_months():
    import math
    df = _make_df([
        {"שם פרטי": "ה", "טלפון": "050", "סטטוס טיפול": "הושלם",
         "months_since_visit": float("nan"), "יתרה לתשלום": 0, "סוג טיפול": "ניקוי"}
    ])
    result = segment_patients(df)
    assert len(result) == 0


def test_get_summary():
    df = _make_df([
        {"segment": "לא חזר", "יתרה לתשלום": 500},
        {"segment": "לא חזר", "יתרה לתשלום": 300},
        {"segment": "ייעוץ פתוח", "יתרה לתשלום": 0},
        {"segment": "טיפול המשך", "יתרה לתשלום": 1200},
    ])
    summary = get_summary(df)
    assert summary["לא חזר"]["count"] == 2
    assert summary["לא חזר"]["potential"] == 800
    assert summary["ייעוץ פתוח"]["count"] == 1
