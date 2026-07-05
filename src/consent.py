"""
consent.py — מנגנון opt-out ברמת ה-MVP הידני
================================================
מיישם את תת-הקבוצה מתוך אפיון ה-consent שרלוונטית למערכת הנוכחית
(שליחה ידנית דרך לינקי wa.me, ללא DB/API):

1. `validate_templates` — Fail-safe בקוד: כל תבנית הודעה חייבת לכלול
   שורת opt-out. אם תבנית כלשהי חסרה — המערכת מסרבת לעבד. כך אין
   דרך לשלוח הודעת שיווק בלי אפשרות הסרה (רוח §3/§7 באפיון).

2. `load_suppression` + `filter_suppressed` — רשימת הסרה: מספרים
   שביקשו לא לקבל הודעות מסוננים **לפני** ייצור ההודעות.

הערה: באפיון המלא ההסרה היא per-category ומנוהלת ב-DB. ב-MVP הידני
ההסרה היא גלובלית לפי מספר טלפון — גישה שמרנית ובטוחה יותר. ניהול
per-category נדחה לשלב ה-WhatsApp Business API. ראה docs/whatsapp-consent-spec.md.
"""

import pandas as pd

from src.utils import format_phone

# מחרוזות שנוכחותן מעידה שההודעה כוללת אפשרות הסרה
OPT_OUT_MARKERS = ["הסר", "להפסקת קבלת הודעות"]


def _has_opt_out(text: str) -> bool:
    return any(marker in text for marker in OPT_OUT_MARKERS)


def validate_templates(config) -> None:
    """
    מוודא שכל תבנית ב-MESSAGE_TEMPLATES כוללת שורת opt-out.
    זורק ValueError אם ולו תבנית אחת חסרה — Fail-safe שאי אפשר לעקוף.
    """
    missing = [
        segment for segment, template in config.MESSAGE_TEMPLATES.items()
        if not _has_opt_out(template)
    ]
    if missing:
        raise ValueError(
            "חסרה שורת הסרה (opt-out) בתבניות: "
            + ", ".join(missing)
            + ". לפי דרישות הרגולציה כל הודעה חייבת לכלול אפשרות הסרה."
        )


def load_suppression(file) -> set:
    """
    קורא קובץ (Excel/CSV) של מספרים שביקשו הסרה, ומחזיר set של
    מספרים מנורמלים בפורמט E164. מזהה עמודת טלפון גמישה; אם אין כותרת
    מזוהה — לוקח את העמודה הראשונה.
    """
    if file is None:
        return set()

    name = getattr(file, "name", str(file)).lower()
    if name.endswith(".csv"):
        df = pd.read_csv(file, dtype=str)
    else:
        df = pd.read_excel(file, engine="openpyxl", dtype=str)

    if df.empty:
        return set()

    df.columns = [str(c).strip() for c in df.columns]
    phone_aliases = ["טלפון", "נייד", "phone", "מספר"]
    phone_col = next(
        (c for c in df.columns if c.strip().lower() in
         [a.lower() for a in phone_aliases]),
        df.columns[0],  # נפילה: העמודה הראשונה
    )

    return {
        format_phone(v) for v in df[phone_col]
        if v is not None and str(v).strip() and format_phone(v)
    }


def filter_suppressed(results: list, suppressed_phones: set):
    """
    מסיר מרשימת התוצאות מטופלים שמספרם ברשימת ההסרה.
    מחזיר (kept, suppressed_count).
    """
    if not suppressed_phones:
        return results, 0

    kept = [r for r in results if format_phone(r.get("phone")) not in suppressed_phones]
    return kept, len(results) - len(kept)
