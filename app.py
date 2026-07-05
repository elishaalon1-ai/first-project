"""
app.py — ממשק Streamlit ל-ClinicOS
=====================================
זרימה: בחירת סוג עסק → הזנת שם מרפאה → העלאת Excel → המנוע מסווג
מטופלים לפי סוג הטיפול ומייצר הודעות מתבניות → טבלה + הורדת Excel +
שליחה מדורגת בוואטסאפ.

המנוע (message_engine + הקונפיגים) מייצר את ההודעות בעצמו מתבניות —
ללא Claude API. הנתונים מעובדים בזיכרון בלבד ולא נשמרים.
"""

from io import BytesIO

import pandas as pd
import streamlit as st

from src.clinic_app import process_uploaded
from src.utils import build_wa_link

st.set_page_config(page_title="ClinicOS — שימור מטופלים", layout="wide", page_icon="🦷")

st.markdown(
    """
    <style>
    body { direction: rtl; }
    .stApp { direction: rtl; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🦷 ClinicOS — שימור מטופלים")
st.caption("זיהוי מטופלים לחזרה ויצירת הודעות וואטסאפ מותאמות לפי סוג הטיפול")

# ── בחירת סוג עסק (לפני הכל) ────────────────────────────────────────────────
BUSINESS_LABELS = {
    "מרפאת שיניים": "dental",
    "קליניקת אסתטיקה": "aesthetics",
}

business_label = st.radio(
    "סוג העסק",
    list(BUSINESS_LABELS.keys()),
    horizontal=True,
)
business_type = BUSINESS_LABELS[business_label]

# ── סרגל צד — פרטי המרפאה ───────────────────────────────────────────────────
with st.sidebar:
    st.header("הגדרות המרפאה")
    clinic_name = st.text_input("שם המרפאה", placeholder="מרפאת ד״ר כהן")
    clinic_phone = st.text_input(
        "מספר וואטסאפ עסקי (אופציונלי)",
        placeholder="0501234567",
        help="ההודעות נשלחות מהוואטסאפ העסקי של המרפאה ממילא. "
             "המספר משמש רק ללינק קביעת התור שבתוך ההודעה.",
    )
    st.divider()
    st.caption("הנתונים מעובדים בזיכרון בלבד ולא נשמרים בשרת.")

# ── העלאת קובץ ──────────────────────────────────────────────────────────────
uploaded_file = st.file_uploader("העלה קובץ Excel מהמערכת", type=["xlsx"])

suppression_file = st.file_uploader(
    "רשימת הסרה (אופציונלי) — מספרים שביקשו לא לקבל הודעות",
    type=["xlsx", "csv"],
    help="קובץ עם עמודת טלפון. מטופלים שמספרם כאן יסוננו ולא יקבלו הודעה.",
)

if uploaded_file and st.button("נתח מטופלים", type="primary", use_container_width=True):
    if not clinic_name or not clinic_name.strip():
        st.error("יש למלא שם מרפאה בסרגל הצד לפני הניתוח.")
        st.stop()

    with st.spinner("מעבד את הקובץ..."):
        try:
            results, skipped, suppressed_count = process_uploaded(
                uploaded_file, business_type, clinic_name, clinic_phone,
                suppression_file=suppression_file,
            )
        except ValueError as e:
            st.error(str(e))
            st.stop()

    st.session_state["results"] = results
    st.session_state["skipped"] = skipped
    st.session_state["suppressed_count"] = suppressed_count
    st.session_state["send_index"] = 0  # איפוס שליחה מדורגת

# ── הצגת תוצאות ──────────────────────────────────────────────────────────────
if "results" in st.session_state:
    results = st.session_state["results"]
    skipped = st.session_state.get("skipped", {})
    suppressed_count = st.session_state.get("suppressed_count", 0)

    st.divider()

    if suppressed_count:
        st.warning(f"🔕 סוננו {suppressed_count} מטופלים שברשימת ההסרה — לא תישלח אליהם הודעה.")

    if not results:
        st.info("לא נמצאו מטופלים שעומדים בקריטריונים לפנייה.")
    else:
        results_df = pd.DataFrame(results)

        # ── מטריקות ──────────────────────────────────────────────────────────
        st.subheader("סיכום")
        total = len(results_df)
        seg_counts = results_df["segment"].value_counts()

        cols = st.columns(len(seg_counts) + 1)
        with cols[0]:
            st.metric("👥 סה״כ לפנייה", f"{total}")
        for col, (segment, count) in zip(cols[1:], seg_counts.items()):
            with col:
                st.metric(segment, f"{count}")

        # ── דילוגים ──────────────────────────────────────────────────────────
        total_skipped = sum(len(rows) for rows in skipped.values())
        if total_skipped:
            with st.expander(f"⚠️ דילגנו על {total_skipped} שורות — לחץ לפירוט"):
                for category, rows in skipped.items():
                    st.markdown(f"**{category}** — {len(rows)} שורות")
                    # מציגים עד 10 דוגמאות לכל קטגוריה
                    for detail in rows[:10]:
                        st.caption(f"• {detail}")

        st.divider()

        # ── סינון + טבלה ─────────────────────────────────────────────────────
        st.subheader("טבלת הודעות")
        segments_available = ["הכל"] + list(seg_counts.index)
        selected = st.selectbox("סנן לפי סגמנט", segments_available)

        display_df = (
            results_df if selected == "הכל"
            else results_df[results_df["segment"] == selected]
        )

        # עמודת לינק wa.me לשליחה למטופל (יוצא מהוואטסאפ של המרפאה)
        table = display_df.copy()
        table["wa.me"] = table.apply(
            lambda r: build_wa_link(r["phone"], r["message"]), axis=1
        )
        table = table.rename(columns={
            "name": "שם", "phone": "טלפון", "treatment": "טיפול",
            "months": "חודשים", "segment": "סגמנט", "message": "הודעה",
        })
        st.dataframe(
            table[["שם", "טלפון", "טיפול", "חודשים", "סגמנט", "הודעה", "wa.me"]],
            use_container_width=True,
            hide_index=True,
            column_config={"wa.me": st.column_config.LinkColumn("שלח", display_text="📲 שלח")},
        )

        # ── הורדת Excel ──────────────────────────────────────────────────────
        buffer = BytesIO()
        display_df.to_excel(buffer, index=False, engine="openpyxl")
        st.download_button(
            "⬇️ הורד את הטבלה כ-Excel",
            data=buffer.getvalue(),
            file_name="הודעות_מוכנות.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
        )

        st.divider()

        # ── שליחה מדורגת ─────────────────────────────────────────────────────
        st.subheader("📲 שליחה מדורגת")
        st.caption(
            "שולחים הודעה אחת בכל פעם כדי לא להיחסם בוואטסאפ. "
            "פתחו את וואטסאפ Web עם המספר העסקי של המרפאה, ולחצו 'שלח ועבור לבא'."
        )

        send_rows = [r for r in results if build_wa_link(r["phone"], r["message"])]
        send_total = len(send_rows)
        idx = st.session_state.get("send_index", 0)

        if idx < send_total:
            row = send_rows[idx]
            wa_link = build_wa_link(row["phone"], row["message"])

            st.info(f"**{row['name']}** | {row['segment']} | {row['phone']}")
            st.code(row["message"], language=None)
            st.progress(idx / send_total, text=f"נשלחו {idx} מתוך {send_total}")

            c_send, c_skip, c_reset = st.columns([2, 1, 1])
            with c_send:
                st.link_button(
                    f"📲 שלח ועבור לבא ({idx + 1}/{send_total})",
                    url=wa_link,
                    use_container_width=True,
                )
            with c_skip:
                if st.button("דלג ►", use_container_width=True):
                    st.session_state["send_index"] = idx + 1
                    st.rerun()
            with c_reset:
                if st.button("התחל מחדש", use_container_width=True):
                    st.session_state["send_index"] = 0
                    st.rerun()
        else:
            st.success(f"✅ סיום! עברת על כל {send_total} ההודעות.")
            if st.button("התחל מחדש"):
                st.session_state["send_index"] = 0
                st.rerun()
