# ClinicOS — מערכת שימור והחזרת מטופלים

מערכת לשימור והחזרת מטופלים למרפאות שיניים ואסתטיקה. המערכת קוראת קבצי Excel, מזהה מטופלים שלא חזרו / ייעוצים שלא נסגרו / טיפולים הדורשים המשך, ומייצרת עבורם הודעות וואטסאפ מותאמות אישית באמצעות Claude API.

## התקנה

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

הגדרת מפתח API — העתק את `.env.example` ל-`.env` ומלא את `ANTHROPIC_API_KEY`:

```bash
cp .env.example .env
```

## הרצה

```bash
streamlit run app.py
```

## בדיקות

```bash
pytest
```

הרצת קובץ בדיקה בודד:

```bash
pytest tests/test_segmentation.py
```

## מבנה הפרויקט

- `app.py` — ממשק Streamlit (העלאת Excel, סגמנטציה, ייצור הודעות, לינקים לוואטסאפ)
- `src/excel_reader.py` — קריאת Excel, מיפוי עמודות, חישוב חודשים מאז ביקור אחרון
- `src/segmentation.py` — חלוקת מטופלים לסגמנטים (לא חזר / ייעוץ פתוח / טיפול המשך)
- `src/message_generator.py` — ייצור הודעות מותאמות אישית דרך Claude API
- `src/utils.py` — פורמט מספרי טלפון ובניית לינקי `wa.me`
- `tests/` — בדיקות pytest
