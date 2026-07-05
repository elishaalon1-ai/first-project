"""
בדיקות למנגנון ה-consent / opt-out ברמת ה-MVP.
"""

from io import BytesIO
from types import SimpleNamespace

import pandas as pd
import pytest

import config_dental
import config_aesthetics
from src.consent import validate_templates, load_suppression, filter_suppressed
from src.clinic_app import process_uploaded


def _make_xlsx(rows) -> BytesIO:
    buffer = BytesIO()
    pd.DataFrame(rows).to_excel(buffer, index=False, engine="openpyxl")
    buffer.seek(0)
    return buffer


# ── guard על תבניות ──────────────────────────────────────────────────────────

def test_all_dental_templates_have_opt_out():
    validate_templates(config_dental)  # לא אמור לזרוק


def test_all_aesthetics_templates_have_opt_out():
    validate_templates(config_aesthetics)  # לא אמור לזרוק


def test_validate_templates_raises_when_missing():
    fake = SimpleNamespace(MESSAGE_TEMPLATES={"סגמנט": "הודעה שיווקית ללא אפשרות ביטול"})
    with pytest.raises(ValueError, match="opt-out"):
        validate_templates(fake)


# ── רשימת הסרה ───────────────────────────────────────────────────────────────

def test_load_suppression_normalizes_phones():
    xlsx = _make_xlsx([{"טלפון": "0501234567"}, {"טלפון": "052-1112222"}])
    suppressed = load_suppression(xlsx)
    assert "972501234567" in suppressed
    assert "972521112222" in suppressed


def test_filter_suppressed_removes_matching():
    results = [
        {"name": "א", "phone": "0501234567"},
        {"name": "ב", "phone": "0521112222"},
    ]
    kept, count = filter_suppressed(results, {"972501234567"})
    assert count == 1
    assert [r["name"] for r in kept] == ["ב"]


def test_suppression_matching_is_normalization_insensitive():
    # ברשימה מופיע בפורמט מקומי, בתוצאות בפורמט בינלאומי — צריך להתאים
    results = [{"name": "א", "phone": "972501234567"}]
    kept, count = filter_suppressed(results, load_suppression(
        _make_xlsx([{"טלפון": "0501234567"}])
    ))
    assert count == 1
    assert kept == []


# ── אינטגרציה מקצה לקצה ──────────────────────────────────────────────────────

def test_process_uploaded_filters_suppressed_patient():
    patients = _make_xlsx([{
        "שם פרטי": "דנה", "טלפון": "0501234567",
        "סוג טיפול": "שיננית", "תאריך ביקור אחרון": "2024-01-01",
    }])
    suppression = _make_xlsx([{"טלפון": "0501234567"}])
    results, skipped, suppressed_count = process_uploaded(
        patients, "dental", "מרפאת בדיקה", suppression_file=suppression
    )
    assert results == []
    assert suppressed_count == 1
