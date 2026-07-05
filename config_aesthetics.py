"""
config_aesthetics.py — הגדרות לקליניקות אסתטיקה
==================================================
מבוסס על "פרוטוקול אסתטיקה — גרסה מפושטת".
תבניות ההודעה מתאימות לעולם האסתטיקה (טון, מסר, אופי הקשר עם הלקוח).
"""

# ---------- פרטי הקליניקה ----------

CLINIC_INFO = {
    "name": "הקליניקה",
    "whatsapp_phone": "972501234567",
    "business_type": "aesthetics",
}


# ---------- כללים לפי סוג טיפול ----------

TREATMENT_RULES = {
    # קבוצה 1: רענון תקופתי
    "בוטוקס":           {"segment": "רענון",   "months_threshold": 4},
    "דיספורט":          {"segment": "רענון",   "months_threshold": 4},
    "הזרקת רעלן":       {"segment": "רענון",   "months_threshold": 4},
    "פילר":             {"segment": "רענון",   "months_threshold": 9},
    "חומצה היאלורונית": {"segment": "רענון",   "months_threshold": 9},
    "מילוי שפתיים":     {"segment": "רענון",   "months_threshold": 9},
    "מילוי שקעי עיניים":{"segment": "רענון",   "months_threshold": 9},
    "פילינג כימי":      {"segment": "רענון",   "months_threshold": 3},
    "טיפול פנים":       {"segment": "רענון",   "months_threshold": 2},
    "HydraFacial":      {"segment": "רענון",   "months_threshold": 2},
    "הסרת שיער בלייזר": {"segment": "רענון",   "months_threshold": 12},

    # קבוצה 2: ייעוץ פתוח
    "ייעוץ הזרקות":     {"segment": "ייעוץ",   "months_threshold": 2},
    "ייעוץ בוטוקס":     {"segment": "ייעוץ",   "months_threshold": 2},
    "ייעוץ פילר":       {"segment": "ייעוץ",   "months_threshold": 2},
    "ייעוץ לייזר":      {"segment": "ייעוץ",   "months_threshold": 2},
    "ייעוץ הסרת שיער":  {"segment": "ייעוץ",   "months_threshold": 2},
    "ייעוץ טיפולי עור": {"segment": "ייעוץ",   "months_threshold": 2},
    "ייעוץ מיצוק":      {"segment": "ייעוץ",   "months_threshold": 3},
    "ייעוץ הצערה":      {"segment": "ייעוץ",   "months_threshold": 3},
    "ייעוץ אסתטי":      {"segment": "ייעוץ",   "months_threshold": 2},
}


# ---------- תבניות הודעה ----------
# שני סגמנטים בלבד באסתטיקה: רענון תקופתי + ייעוץ פתוח.

MESSAGE_TEMPLATES = {
    "רענון": (
        "היי {first_name}, כאן {clinic_name}.\n"
        "עברו {months} חודשים מאז ה{treatment} האחרון שלך.\n"
        "זה בערך הזמן שבו האפקט מתחיל לדעוך — נשמח לראות אותך שוב לרענון.\n\n"
        "לקביעת תור: {wa_link}\n\n"
        "להפסקת קבלת הודעות — השב/י \"הסר\"."
    ),

    "ייעוץ": (
        "שלום {first_name}, כאן {clinic_name}.\n"
        "לפני {months} חודשים נפגשנו ל{treatment}.\n"
        "אם הנושא עדיין מתאים — נשמח לענות על שאלות ולעזור להתקדם.\n\n"
        "לקביעת תור: {wa_link}\n\n"
        "להפסקת קבלת הודעות — השב/י \"הסר\"."
    ),
}
