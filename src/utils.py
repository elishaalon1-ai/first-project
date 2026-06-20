import re
from urllib.parse import quote


def format_phone(phone) -> str:
    if not phone:
        return ""
    phone = str(phone).strip()
    phone = re.sub(r"[^\d]", "", phone)
    if phone.startswith("972"):
        return phone
    if phone.startswith("0"):
        phone = "972" + phone[1:]
    else:
        phone = "972" + phone
    return phone


def build_wa_link(phone, opening_text: str = "") -> str:
    formatted = format_phone(phone)
    if not formatted:
        return ""
    base = f"https://wa.me/{formatted}"
    if opening_text:
        base += f"?text={quote(opening_text)}"
    return base
