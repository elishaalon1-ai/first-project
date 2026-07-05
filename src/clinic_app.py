"""
clinic_app.py — אדפטר בין ממשק Streamlit למנוע ההודעות
=========================================================
המודול הזה מגשר בין הממשק ל-`message_engine.py` בלי לגעת בקבצי המקור
(המנוע ושני קבצי הקונפיג). הוא:

1. טוען את הקונפיג המתאים (שיניים / אסתטיקה).
2. מחליף את פרטי המרפאה (שם + טלפון) בערכים שהוזנו במסך.
3. מריץ את המנוע שורה-שורה, ואוסף גם את ההודעות המוכנות וגם את
   פירוט השורות שדולגו (כדי להציג אותן בצורה ידידותית בממשק).

עיצוב שמירת פרטיות: עיבוד בזיכרון בלבד, ללא שמירת קבצים וללא רישום
(logging) של תוכן הנתונים.
"""

from types import SimpleNamespace

import pandas as pd

import message_engine
from src.consent import validate_templates, load_suppression, filter_suppressed


def _build_runtime_config(business_type: str, clinic_name: str, clinic_phone: str):
    """
    טוען את קובץ הקונפיג של סוג העסק, ובונה עותף (wrapper) שמחליף את
    CLINIC_INFO בשם ובטלפון שהוזנו במסך. שאר הכללים (TREATMENT_RULES,
    MESSAGE_TEMPLATES) נשארים בדיוק כפי שהם בקובץ המקור.
    """
    config = message_engine.load_config(business_type)

    # פרטי מרפאה לפי המסך, עם נפילה לערכי ברירת המחדל שבקונפיג
    clinic_info = dict(config.CLINIC_INFO)
    if clinic_name and clinic_name.strip():
        clinic_info["name"] = clinic_name.strip()
    if clinic_phone and clinic_phone.strip():
        clinic_info["whatsapp_phone"] = clinic_phone.strip()

    # SimpleNamespace חושף את אותם שדות כמו מודול הקונפיג, כך
    # ש-process_patient עובד מולו בלי שינוי.
    return SimpleNamespace(
        TREATMENT_RULES=config.TREATMENT_RULES,
        MESSAGE_TEMPLATES=config.MESSAGE_TEMPLATES,
        CLINIC_INFO=clinic_info,
    )


def process_uploaded(file, business_type: str, clinic_name: str,
                     clinic_phone: str = "", suppression_file=None):
    """
    מקבל קובץ Excel שהועלה, סוג עסק, פרטי מרפאה, ורשימת הסרה אופציונלית —
    ומחזיר:
      results          — רשימת dict-ים של הודעות מוכנות לשליחה
      skipped          — dict של {סיבת דילוג: [פירוט שורות]}
      suppressed_count — כמה מטופלים סוננו בגלל רשימת ההסרה

    זורק ValueError אם חסרה עמודת חובה, או אם תבנית כלשהי חסרה שורת opt-out.
    """
    config = _build_runtime_config(business_type, clinic_name, clinic_phone)

    # Fail-safe רגולטורי: כל תבנית חייבת לכלול אפשרות הסרה
    validate_templates(config)

    suppressed_phones = load_suppression(suppression_file)

    df = pd.read_excel(file, engine="openpyxl")
    df.columns = df.columns.str.strip()

    # זיהוי עמודות גמיש (לפי ה-aliases שבמנוע)
    columns = {}
    for field in message_engine.COLUMN_ALIASES:
        col = message_engine.find_column(df, field)
        if col is None:
            aliases = ", ".join(message_engine.COLUMN_ALIASES[field])
            raise ValueError(
                f"לא נמצאה עמודה עבור '{field}'. שמות אפשריים: {aliases}"
            )
        columns[field] = col

    results = []
    skipped = {}

    for _, row in df.iterrows():
        result, reason = message_engine.process_patient(row, columns, config)
        if result:
            results.append(result)
        elif reason:
            # מקבצים לפי קטגוריית הסיבה (החלק שלפני הנקודתיים)
            category = reason.split(":")[0].strip()
            skipped.setdefault(category, []).append(reason)

    # סינון מטופלים שברשימת ההסרה (opt-out)
    results, suppressed_count = filter_suppressed(results, suppressed_phones)

    return results, skipped, suppressed_count
