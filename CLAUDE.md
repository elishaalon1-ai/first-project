# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

מערכת לשימור והחזרת מטופלים למרפאות שיניים ואסתטיקה. המערכת מזהה מטופלים שדורשים פנייה **לפי סוג הטיפול הספציפי** (שיננית כל חצי שנה, בוטוקס כל 4 חודשים וכו'), ומייצרת עבורם הודעות וואטסאפ מתבניות. הנתונים נקראים מקבצי Excel.

## Tech Stack

- **Python** — שפת הפיתוח הראשית
- **Streamlit** — ממשק המשתמש
- **pandas** — קריאה ועיבוד נתוני Excel
- **openpyxl** — תמיכה בקבצי `.xlsx`

ההודעות נוצרות **מתבניות דטרמיניסטיות, לא דרך Claude API** — לעקביות (דרישת מטא), צפיוּת ועלות אפסית.

## Architecture

- `message_engine.py` (שורש) — המנוע: זיהוי עמודות, חישוב חודשים מאז ביקור, סיווג לפי סוג טיפול, מילוי תבנית. **קובץ מקור — לא לשנות.**
- `config_dental.py` / `config_aesthetics.py` (שורש) — `TREATMENT_RULES` ו-`MESSAGE_TEMPLATES` לכל סוג עסק. **קבצי מקור** — שינוי התנהגות נעשה כאן, לא בלוגיקה.
- `src/clinic_app.py` — אדפטר בין Streamlit למנוע (מחליף פרטי מרפאה, אוסף דילוגים).
- `src/consent.py` — Fail-safe רגולטורי: **כל תבנית חייבת לכלול opt-out** (`validate_templates`), ורשימת הסרה מסננת מספרים לפני ייצור.
- `src/utils.py` — פורמט טלפון ובניית לינקי `wa.me`.
- `app.py` — ממשק Streamlit.

## Regulatory / Consent

כל הודעה מסווגת marketing/recall — אין נתיב פטור מ-opt-out. אפיון מלא (כולל שלב ה-WhatsApp Business API העתידי) והתיקונים: `docs/whatsapp-consent-spec.md`. ב-MVP הידני יושמו guard על התבניות + רשימת הסרה גלובלית לפי מספר.

## `.claude/` Directory

תחת `.claude/` יושבים:
- `agents/` — סוכנים מותאמים לפרויקט
- `skills/` — כישורים (skills) ייעודיים
- `commands/` — פקודות slash מותאמות
