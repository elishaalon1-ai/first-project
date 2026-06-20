import os
import anthropic
import pandas as pd
from dotenv import load_dotenv
from .utils import build_wa_link

load_dotenv()

SYSTEM_PROMPT = """אתה עוזר שכותב הודעות וואטסאפ למטופלי מרפאת שיניים ואסתטיקה.
הכללים:
- פנייה אישית בשם פרטי בלבד
- טון חם, אנושי ומקצועי — לא שיווקי
- עברית תקנית, קצרה (3-4 משפטים מקסימום)
- לא מזכיר כסף, חובות או יתרות
- לא מזכיר שעבר זמן רב
- מתאים לפי סוג הסגמנט שמסופק"""

SEGMENT_INSTRUCTIONS = {
    "לא חזר": "המטופל סיים טיפול ולא חזר. הזמן אותו לביקור בדיקה/מעקב.",
    "ייעוץ פתוח": "המטופל הגיע לייעוץ אך לא סגר טיפול. הצע לחזור לשאלות ולהתחיל.",
    "טיפול המשך": "המטופל באמצע טיפול שדורש המשך. הזכר לו לקבוע תור להמשך הטיפול.",
}

GENERIC_MESSAGE = "שלום! אנחנו שמחים לעדכן שאנחנו כאן עבורך. נשמח לראותך בקרוב במרפאה. 😊"


def _build_prompt(row: dict, clinic_name: str, segment: str) -> str:
    first_name = str(row.get("שם פרטי") or "").strip()
    treatment = str(row.get("סוג טיפול") or "").strip()
    instruction = SEGMENT_INSTRUCTIONS.get(segment, "")

    return (
        f"שם המטופל: {first_name}\n"
        f"סוג טיפול: {treatment}\n"
        f"שם המרפאה: {clinic_name}\n"
        f"הנחיה: {instruction}\n\n"
        f"כתוב הודעת וואטסאפ קצרה ואישית."
    )


def generate_messages(
    df: pd.DataFrame,
    clinic_name: str,
    clinic_phone: str,
    progress_callback=None,
) -> pd.DataFrame:
    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
    df = df.copy()
    messages = []

    for i, row in df.iterrows():
        try:
            prompt = _build_prompt(row.to_dict(), clinic_name, row["segment"])
            response = client.messages.create(
                model="claude-haiku-4-5-20251001",
                max_tokens=300,
                system=SYSTEM_PROMPT,
                messages=[{"role": "user", "content": prompt}],
            )
            text = response.content[0].text.strip()
            wa_link = build_wa_link(clinic_phone, f"שלום {clinic_name}")
            full_message = f"{text}\n\n📲 {wa_link}"
        except Exception:
            full_message = GENERIC_MESSAGE

        messages.append(full_message)

        if progress_callback:
            progress_callback(i + 1, len(df))

    df["message"] = messages
    return df
