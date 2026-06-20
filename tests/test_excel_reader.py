import pytest
import pandas as pd
from io import BytesIO
from src.excel_reader import map_columns, calculate_months_since_visit


def _make_df(**kwargs):
    defaults = {
        "שם פרטי": ["דנה"],
        "שם משפחה": ["לוי"],
        "טלפון": ["0501234567"],
        "סוג טיפול": ["לבנת שיניים"],
        "תאריך ביקור אחרון": ["2024-01-01"],
        "סטטוס טיפול": ["הושלם"],
        "יתרה לתשלום": [0],
    }
    defaults.update(kwargs)
    return pd.DataFrame(defaults)


def test_map_columns_canonical():
    df = _make_df()
    result = map_columns(df)
    assert "שם פרטי" in result.columns
    assert "טלפון" in result.columns


def test_map_columns_aliases():
    df = pd.DataFrame({
        "שם": ["דנה"],
        "משפחה": ["לוי"],
        "נייד": ["050"],
        "טיפול": ["השתלה"],
        "ביקור אחרון": ["2023-06-01"],
        "סטטוס": ["הושלם"],
        "יתרה": [500],
    })
    result = map_columns(df)
    assert "שם פרטי" in result.columns
    assert "טלפון" in result.columns
    assert "תאריך ביקור אחרון" in result.columns


def test_map_columns_missing_required():
    df = pd.DataFrame({"שם פרטי": ["א"]})
    with pytest.raises(ValueError, match="עמודות חובה חסרות"):
        map_columns(df)


def test_calculate_months_recent():
    df = _make_df(**{"תאריך ביקור אחרון": [pd.Timestamp.now().strftime("%Y-%m-%d")]})
    df = map_columns(df)
    result = calculate_months_since_visit(df)
    assert result["months_since_visit"].iloc[0] < 1


def test_calculate_months_old():
    df = _make_df(**{"תאריך ביקור אחרון": ["2023-01-01"]})
    df = map_columns(df)
    result = calculate_months_since_visit(df)
    assert result["months_since_visit"].iloc[0] > 12


def test_calculate_months_invalid_date():
    df = _make_df(**{"תאריך ביקור אחרון": ["not-a-date"]})
    df = map_columns(df)
    result = calculate_months_since_visit(df)
    import math
    assert math.isnan(result["months_since_visit"].iloc[0])


def test_calculate_months_missing_date():
    df = _make_df(**{"תאריך ביקור אחרון": [None]})
    df = map_columns(df)
    result = calculate_months_since_visit(df)
    import math
    assert math.isnan(result["months_since_visit"].iloc[0])
