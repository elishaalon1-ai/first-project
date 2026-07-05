"""
message_engine.py — מנוע יצירת הודעות
========================================
מנוע אחד שתומך בשני סוגי עסקים:
- dental: מרפאות שיניים
- aesthetics: קליניקות אסתטיקה

המנוע טוען את הקונפיג המתאים לפי הפרמטר ומריץ את אותה לוגיקה.

איך מריצים:
    python message_engine.py <business_type> <input_file.xlsx>

דוגמאות:
    python message_engine.py dental מטופלים_שיניים.xlsx
    python message_engine.py aesthetics לקוחות_אסתטיקה.xlsx
"""

import sys
import urllib.parse
import importlib
from datetime import datetime, date
from pathlib import Path

import pandas as pd


COLUMN_ALIASES = {
    "first_name":   ["שם פרטי", "שם", "first_name", "FirstName"],
    "phone":        ["טלפון", "נייד", "טלפון נייד", "phone", "Phone"],
    "treatment":    ["סוג טיפול", "טיפול", "סוג הטיפול", "treatment"],
    "last_visit":   ["תאריך ביקור אחרון", "ביקור אחרון", "תאריך אחרון",
                     "תאריך טיפול אחרון", "תאריך", "last_visit"],
}

BUSINESS_CONFIGS = {
    "dental":     "config_dental",
    "aesthetics": "config_aesthetics",
}


def load_config(business_type):
    if business_type not in BUSINESS_CONFIGS:
        raise ValueError(
            f"סוג עסק לא מוכר: '{business_type}'. "
            f"הסוגים הנתמכים: {list(BUSINESS_CONFIGS.keys())}"
        )
    return importlib.import_module(BUSINESS_CONFIGS[business_type])


def find_column(df, field):
    for alias in COLUMN_ALIASES[field]:
        if alias in df.columns:
            return alias
    return None


def months_between(visit_date, today=None):
    if today is None:
        today = date.today()
    try:
        if isinstance(visit_date, str):
            for fmt in ("%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y", "%d.%m.%Y"):
                try:
                    visit = datetime.strptime(visit_date, fmt).date()
                    break
                except ValueError:
                    continue
            else:
                return None
        elif isinstance(visit_date, datetime):
            visit = visit_date.date()
        elif isinstance(visit_date, date):
            visit = visit_date
        else:
            return None
        return (today.year - visit.year) * 12 + (today.month - visit.month)
    except Exception:
        return None


def build_whatsapp_link(first_name, clinic_info):
    text = f"היי, אני {first_name}, אשמח לקבוע תור"
    return f"https://wa.me/{clinic_info['whatsapp_phone']}?text={urllib.parse.quote(text)}"


def normalize_treatment(treatment_str, treatment_rules):
    if not treatment_str or pd.isna(treatment_str):
        return None
    treatment_str = str(treatment_str).strip()
    if treatment_str in treatment_rules:
        return treatment_str
    for rule_treatment in treatment_rules:
        if rule_treatment in treatment_str or treatment_str in rule_treatment:
            return rule_treatment
    return None


def process_patient(row, columns, config, today=None):
    first_name = row.get(columns["first_name"])
    phone = row.get(columns["phone"])
    treatment_raw = row.get(columns["treatment"])
    last_visit = row.get(columns["last_visit"])

    if pd.isna(first_name) or not str(first_name).strip():
        return None, "שם חסר"
    if pd.isna(phone) or not str(phone).strip():
        return None, "טלפון חסר"
    if pd.isna(treatment_raw):
        return None, "טיפול חסר"
    if pd.isna(last_visit):
        return None, "תאריך חסר"

    treatment = normalize_treatment(treatment_raw, config.TREATMENT_RULES)
    if treatment is None:
        return None, f"סוג טיפול לא מזוהה: {treatment_raw}"

    rule = config.TREATMENT_RULES[treatment]
    months = months_between(last_visit, today)
    if months is None:
        return None, f"תאריך לא תקין: {last_visit}"
    if months < rule["months_threshold"]:
        return None, f"מוקדם מדי ({months}/{rule['months_threshold']} חודשים)"

    segment = rule["segment"]
    template = config.MESSAGE_TEMPLATES[segment]
    message = template.format(
        first_name=str(first_name).strip(),
        treatment=treatment,
        months=months,
        clinic_name=config.CLINIC_INFO["name"],
        wa_link=build_whatsapp_link(str(first_name).strip(), config.CLINIC_INFO),
    )

    return {
        "name": str(first_name).strip(),
        "phone": str(phone).strip(),
        "treatment": treatment,
        "months": months,
        "segment": segment,
        "message": message,
    }, None


def run(input_file, business_type):
    config = load_config(business_type)
    print(f"סוג עסק: {business_type}")
    print(f"קליניקה: {config.CLINIC_INFO['name']}")
    print(f"קורא: {input_file}")

    df = pd.read_excel(input_file)
    print(f"נמצאו {len(df)} שורות.")

    columns = {}
    for field in COLUMN_ALIASES:
        col = find_column(df, field)
        if col is None:
            print(f"שגיאה: לא נמצאה עמודה לשדה '{field}'.")
            print(f"  שמות שמחפש: {COLUMN_ALIASES[field]}")
            return []
        columns[field] = col
    print(f"זוהו עמודות: {columns}\n")

    to_send = []
    skipped = {"שם חסר": 0, "טלפון חסר": 0, "טיפול חסר": 0,
               "תאריך חסר": 0, "סוג טיפול לא מזוהה": 0,
               "תאריך לא תקין": 0, "מוקדם מדי": 0}

    for _, row in df.iterrows():
        result, reason = process_patient(row, columns, config)
        if result:
            to_send.append(result)
        elif reason:
            for key in skipped:
                if reason.startswith(key):
                    skipped[key] += 1
                    break

    print(f"מטופלים/לקוחות לפנייה: {len(to_send)}")
    print(f"דילוגים:")
    for reason, count in skipped.items():
        if count > 0:
            print(f"  {reason}: {count}")

    if to_send:
        print(f"\nפילוח לפי סגמנט:")
        segments = {}
        for item in to_send:
            segments[item["segment"]] = segments.get(item["segment"], 0) + 1
        for seg, count in segments.items():
            print(f"  {seg}: {count}")

    return to_send


def save_output(messages, output_file):
    if not messages:
        print("\nאין הודעות לשמירה.")
        return
    df = pd.DataFrame(messages)
    df.to_excel(output_file, index=False)
    print(f"\nנשמר: {output_file}")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("שימוש: python message_engine.py <business_type> <input_file.xlsx>")
        print(f"סוגי עסק נתמכים: {list(BUSINESS_CONFIGS.keys())}")
        sys.exit(1)

    business_type = sys.argv[1]
    input_path = sys.argv[2]
    output_path = Path(input_path).with_name("הודעות_מוכנות.xlsx")

    messages = run(input_path, business_type)
    save_output(messages, output_path)
