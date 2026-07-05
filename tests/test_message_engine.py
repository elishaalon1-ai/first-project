"""
בדיקות למנוע ההודעות דרך האדפטר (src/clinic_app.py).
בודקות את שני סוגי העסקים: טיפול מוכר מעבר לסף → הודעה,
טיפול לא מזוהה → דילוג, מוקדם מדי → דילוג.
"""

from io import BytesIO

import pandas as pd

from src.clinic_app import process_uploaded


def _make_xlsx(rows) -> BytesIO:
    """בונה קובץ Excel בזיכרון מרשימת dict-ים."""
    buffer = BytesIO()
    pd.DataFrame(rows).to_excel(buffer, index=False, engine="openpyxl")
    buffer.seek(0)
    return buffer


# ── שיניים ───────────────────────────────────────────────────────────────────

def test_dental_known_treatment_generates_message():
    xlsx = _make_xlsx([{
        "שם פרטי": "דנה", "טלפון": "0501234567",
        "סוג טיפול": "שיננית", "תאריך ביקור אחרון": "2024-01-01",
    }])
    results, skipped, _ = process_uploaded(xlsx, "dental", "מרפאת בדיקה")
    assert len(results) == 1
    assert results[0]["segment"] == "תקופתי"
    assert "דנה" in results[0]["message"]
    assert "מרפאת בדיקה" in results[0]["message"]


def test_dental_unknown_treatment_skipped():
    xlsx = _make_xlsx([{
        "שם פרטי": "דנה", "טלפון": "0501234567",
        "סוג טיפול": "טיפול שלא קיים במאגר", "תאריך ביקור אחרון": "2024-01-01",
    }])
    results, skipped, _ = process_uploaded(xlsx, "dental", "מרפאת בדיקה")
    assert len(results) == 0
    assert any("לא מזוהה" in cat for cat in skipped)


def test_dental_too_early_skipped():
    # שיננית דורשת 6 חודשים; ביקור לפני חודש → מוקדם מדי
    recent = (pd.Timestamp.now() - pd.Timedelta(days=20)).strftime("%Y-%m-%d")
    xlsx = _make_xlsx([{
        "שם פרטי": "דנה", "טלפון": "0501234567",
        "סוג טיפול": "שיננית", "תאריך ביקור אחרון": recent,
    }])
    results, skipped, _ = process_uploaded(xlsx, "dental", "מרפאת בדיקה")
    assert len(results) == 0
    assert any("מוקדם" in cat for cat in skipped)


# ── אסתטיקה ──────────────────────────────────────────────────────────────────

def test_aesthetics_known_treatment_generates_message():
    xlsx = _make_xlsx([{
        "שם פרטי": "מאיה", "טלפון": "0521234567",
        "סוג טיפול": "בוטוקס", "תאריך ביקור אחרון": "2024-01-01",
    }])
    results, skipped, _ = process_uploaded(xlsx, "aesthetics", "קליניקת בדיקה")
    assert len(results) == 1
    assert results[0]["segment"] == "רענון"
    assert "מאיה" in results[0]["message"]
