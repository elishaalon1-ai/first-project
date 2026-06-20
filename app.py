import streamlit as st
import pandas as pd
from src.excel_reader import read_and_prepare
from src.segmentation import segment_patients, get_summary
from src.message_generator import generate_messages
from src.utils import build_wa_link

st.set_page_config(page_title="ClinicOS — שימור מטופלים", layout="wide", page_icon="🦷")

st.markdown(
    """
    <style>
    body { direction: rtl; }
    .stApp { direction: rtl; }
    .metric-label { font-size: 14px; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🦷 ClinicOS — שימור מטופלים")
st.caption("זיהוי מטופלים לחזרה ויצירת הודעות וואטסאפ מותאמות אישית")

# ── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.header("הגדרות המרפאה")
    clinic_name = st.text_input("שם המרפאה", placeholder="מרפאת ד״ר כהן")
    clinic_phone = st.text_input("מספר וואטסאפ עסקי", placeholder="0501234567")
    st.divider()
    st.caption("הנתונים מעובדים בזיכרון בלבד ולא נשמרים.")

# ── File upload ───────────────────────────────────────────────────────────────
uploaded_file = st.file_uploader("העלה קובץ Excel מהמערכת", type=["xlsx"])

if uploaded_file and st.button("נתח מטופלים", type="primary", use_container_width=True):
    if not clinic_name or not clinic_phone:
        st.error("יש למלא שם מרפאה ומספר וואטסאפ בסרגל הצד לפני הניתוח.")
        st.stop()

    with st.spinner("קורא את הקובץ..."):
        try:
            df = read_and_prepare(uploaded_file)
        except ValueError as e:
            st.error(str(e))
            st.stop()

    with st.spinner("מסווג מטופלים לסגמנטים..."):
        df = segment_patients(df)

    if df.empty:
        st.info("לא נמצאו מטופלים שעומדים בקריטריוני הסגמנטציה.")
        st.stop()

    # ── Generate messages ─────────────────────────────────────────────────────
    progress_bar = st.progress(0, text="מייצר הודעות מותאמות...")

    def update_progress(current, total):
        progress_bar.progress(current / total, text=f"מייצר הודעה {current} מתוך {total}...")

    df = generate_messages(df, clinic_name, clinic_phone, progress_callback=update_progress)
    progress_bar.empty()

    st.session_state["results"] = df
    st.session_state["summary"] = get_summary(df)

# ── Display results ───────────────────────────────────────────────────────────
if "results" in st.session_state:
    df = st.session_state["results"]
    summary = st.session_state["summary"]

    st.divider()
    st.subheader("סיכום עסקי")

    cols = st.columns(3)
    segment_colors = {"לא חזר": "🔵", "ייעוץ פתוח": "🟡", "טיפול המשך": "🟢"}

    for col, (segment, data) in zip(cols, summary.items()):
        icon = segment_colors.get(segment, "⚪")
        with col:
            st.metric(
                label=f"{icon} {segment}",
                value=f"{data['count']} מטופלים",
                delta=f"פוטנציאל: ₪{data['potential']:,}" if data["potential"] > 0 else None,
            )

    st.divider()

    # ── Filter & table ────────────────────────────────────────────────────────
    segments_available = ["הכל"] + list(df["segment"].unique())
    selected = st.selectbox("סנן לפי סגמנט", segments_available)

    display_df = df if selected == "הכל" else df[df["segment"] == selected]

    for _, row in display_df.iterrows():
        with st.expander(
            f"{row.get('שם פרטי', '')} {row.get('שם משפחה', '')}  |  "
            f"{row.get('סוג טיפול', '')}  |  {row['segment']}  |  "
            f"{round(row['months_since_visit'], 1)} חודשים"
        ):
            st.text_area("הודעה מוכנה", value=row["message"], height=150, key=f"msg_{_}")

            wa_link = build_wa_link(row.get("טלפון", ""), row["message"])
            col1, col2 = st.columns(2)
            with col1:
                st.code(row["message"], language=None)
            with col2:
                if wa_link:
                    st.link_button("📲 פתח וואטסאפ", url=wa_link, use_container_width=True)
                else:
                    st.warning("מספר טלפון לא תקין")
