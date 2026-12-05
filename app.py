"""Material 3 Expressive (Android 16/17 style) Link-to-QR app for Streamlit."""

from __future__ import annotations

import base64
import html
import io

import qrcode
import streamlit as st

st.set_page_config(
    page_title="QR Link",
    page_icon="📱",
    layout="centered",
    initial_sidebar_state="collapsed",
)

THEMES = {
    "Iris": {
        "swatch": "#5B5CE6",
        "light": {
            "surface": "#FAF8FF",
            "surface_high": "#EEEAF8",
            "surface_highest": "#E5E0F2",
            "primary": "#4F46E5",
            "on_primary": "#FFFFFF",
            "primary_container": "#E0E0FF",
            "on_primary_container": "#100563",
            "tertiary_container": "#FFD8EC",
            "on_tertiary_container": "#3B0029",
            "on_surface": "#1B1B23",
            "on_surface_variant": "#464655",
        },
        "dark": {
            "surface": "#12131A",
            "surface_high": "#1F202B",
            "surface_highest": "#2A2B38",
            "primary": "#BEC2FF",
            "on_primary": "#1E1A78",
            "primary_container": "#363391",
            "on_primary_container": "#E0E0FF",
            "tertiary_container": "#5C2147",
            "on_tertiary_container": "#FFD8EC",
            "on_surface": "#E5E4F0",
            "on_surface_variant": "#C6C5D6",
        },
    },
    "Coral": {
        "swatch": "#FF5722",
        "light": {
            "surface": "#FFF8F6",
            "surface_high": "#F9EAE5",
            "surface_highest": "#F3DFD8",
            "primary": "#D84315",
            "on_primary": "#FFFFFF",
            "primary_container": "#FFDBD0",
            "on_primary_container": "#3B0A00",
            "tertiary_container": "#FFE08B",
            "on_tertiary_container": "#261A00",
            "on_surface": "#231917",
            "on_surface_variant": "#53433F",
        },
        "dark": {
            "surface": "#1A110F",
            "surface_high": "#271D1A",
            "surface_highest": "#322724",
            "primary": "#FFB59E",
            "on_primary": "#5F1600",
            "primary_container": "#852200",
            "on_primary_container": "#FFDBD0",
            "tertiary_container": "#544500",
            "on_tertiary_container": "#FFE08B",
            "on_surface": "#F1DFDA",
            "on_surface_variant": "#D8C2BC",
        },
    },
    "Sage": {
        "swatch": "#0D9488",
        "light": {
            "surface": "#F4FBF9",
            "surface_high": "#E3F1EE",
            "surface_highest": "#D9EAE6",
            "primary": "#0F766E",
            "on_primary": "#FFFFFF",
            "primary_container": "#CCFBF1",
            "on_primary_container": "#042F2E",
            "tertiary_container": "#DCE1FF",
            "on_tertiary_container": "#0D1B4C",
            "on_surface": "#161D1C",
            "on_surface_variant": "#3F4947",
        },
        "dark": {
            "surface": "#0E1514",
            "surface_high": "#1A2221",
            "surface_highest": "#242D2B",
            "primary": "#74D7CB",
            "on_primary": "#003733",
            "primary_container": "#00504A",
            "on_primary_container": "#CCFBF1",
            "tertiary_container": "#2D3C6E",
            "on_tertiary_container": "#DCE1FF",
            "on_surface": "#DDE4E2",
            "on_surface_variant": "#BEC9C6",
        },
    },
    "Plum": {
        "swatch": "#9333EA",
        "light": {
            "surface": "#FCF7FF",
            "surface_high": "#F1E8F8",
            "surface_highest": "#E9DDF2",
            "primary": "#7E22CE",
            "on_primary": "#FFFFFF",
            "primary_container": "#F3E8FF",
            "on_primary_container": "#2E0057",
            "tertiary_container": "#FFD9E2",
            "on_tertiary_container": "#3E001D",
            "on_surface": "#1D1A22",
            "on_surface_variant": "#494552",
        },
        "dark": {
            "surface": "#15121A",
            "surface_high": "#221D29",
            "surface_highest": "#2D2735",
            "primary": "#DFB8FF",
            "on_primary": "#4A0080",
            "primary_container": "#6600AE",
            "on_primary_container": "#F3E8FF",
            "tertiary_container": "#632039",
            "on_tertiary_container": "#FFD9E2",
            "on_surface": "#E8E0EE",
            "on_surface_variant": "#CBC4D4",
        },
    },
}


def make_simple_qr_png(link: str) -> bytes:
    """Generate a clean, classic black-on-white QR code PNG."""
    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=12,
        border=2,
    )
    qr.add_data(link)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


if "link" not in st.session_state:
    st.session_state.link = "https://android.com"
if "theme_name" not in st.session_state:
    st.session_state.theme_name = "Iris"
if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = False

mode_key = "dark" if st.session_state.dark_mode else "light"
c = THEMES[st.session_state.theme_name][mode_key]

st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@500;600;700;800;900&display=swap');

    :root {{
        --m3-surface: {c["surface"]};
        --m3-surface-high: {c["surface_high"]};
        --m3-surface-highest: {c["surface_highest"]};
        --m3-primary: {c["primary"]};
        --m3-on-primary: {c["on_primary"]};
        --m3-primary-container: {c["primary_container"]};
        --m3-on-primary-container: {c["on_primary_container"]};
        --m3-tertiary-container: {c["tertiary_container"]};
        --m3-on-tertiary-container: {c["on_tertiary_container"]};
        --m3-on-surface: {c["on_surface"]};
        --m3-on-surface-variant: {c["on_surface_variant"]};
    }}

    html, body, [class*="css"], .stApp {{
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
        background-color: var(--m3-surface) !important;
        color: var(--m3-on-surface) !important;
    }}

    #MainMenu, footer, header[data-testid="stHeader"] {{
        visibility: hidden;
        height: 0;
    }}

    .block-container {{
        max-width: 440px !important;
        padding: 1.5rem 1.25rem 2.5rem 1.25rem !important;
    }}

    .m3-badge {{
        display: inline-flex;
        align-items: center;
        gap: 6px;
        padding: 7px 14px;
        border-radius: 999px;
        background: var(--m3-tertiary-container);
        color: var(--m3-on-tertiary-container);
        font-size: 11px;
        font-weight: 800;
        letter-spacing: 0.06em;
        margin-bottom: 12px;
    }}

    .m3-hero-title {{
        font-size: 2.35rem;
        font-weight: 900;
        line-height: 1.02;
        letter-spacing: -0.03em;
        margin: 0 0 18px 0;
        color: var(--m3-on-surface);
    }}

    .m3-hero-title span {{
        color: var(--m3-primary);
    }}

    @keyframes m3Pop {{
        0% {{ transform: scale(0.92); opacity: 0.7; }}
        100% {{ transform: scale(1); opacity: 1; }}
    }}

    .m3-qr-stage {{
        background: var(--m3-primary-container);
        border-radius: 36px;
        padding: 26px 20px 20px 20px;
        display: flex;
        flex-direction: column;
        align-items: center;
        gap: 16px;
        margin-bottom: 16px;
    }}

    .m3-qr-frame {{
        background: #FFFFFF;
        border-radius: 30px;
        padding: 16px;
        box-shadow: 0 12px 28px rgba(0, 0, 0, 0.10);
        animation: m3Pop 0.35s cubic-bezier(0.34, 1.56, 0.64, 1);
    }}

    .m3-qr-frame img {{
        display: block;
        width: 215px;
        height: 215px;
        border-radius: 16px;
    }}

    .m3-link-pill {{
        max-width: 100%;
        padding: 7px 14px;
        border-radius: 999px;
        background: rgba(0, 0, 0, 0.08);
        color: var(--m3-on-primary-container);
        font-size: 12px;
        font-weight: 700;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }}

    div[data-testid="stTextInput"] > div > div {{
        background: var(--m3-surface-high) !important;
        border: none !important;
        border-radius: 26px !important;
        padding: 6px 14px !important;
        box-shadow: none !important;
    }}

    div[data-testid="stTextInput"] input {{
        color: var(--m3-on-surface) !important;
        font-weight: 600 !important;
        font-size: 15px !important;
    }}

    div[data-testid="stTextInput"] label {{
        display: none !important;
    }}

    .stButton > button[kind="primary"] {{
        background: var(--m3-primary) !important;
        color: var(--m3-on-primary) !important;
        border: none !important;
        border-radius: 999px !important;
        height: 54px !important;
        font-weight: 800 !important;
        font-size: 15px !important;
        transition: transform 0.18s cubic-bezier(0.34, 1.56, 0.64, 1) !important;
    }}

    .stButton > button[kind="primary"]:hover {{
        transform: scale(1.02);
    }}

    .stDownloadButton > button, .stButton > button[kind="secondary"] {{
        background: var(--m3-surface-highest) !important;
        color: var(--m3-on-surface) !important;
        border: none !important;
        border-radius: 20px !important;
        height: 54px !important;
        font-weight: 700 !important;
    }}

    div[data-testid="stRadio"] > div {{
        flex-direction: row !important;
        gap: 8px !important;
        background: var(--m3-surface-high);
        padding: 6px 12px;
        border-radius: 999px;
        justify-content: space-between;
    }}

    div[data-testid="stRadio"] label {{
        font-size: 12px !important;
        font-weight: 700 !important;
        color: var(--m3-on-surface) !important;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

# Top bar: theme seed picker + dark mode toggle
top_left, top_right = st.columns([3, 1])
with top_left:
    selected_theme = st.radio(
        "Theme",
        options=list(THEMES.keys()),
        index=list(THEMES.keys()).index(st.session_state.theme_name),
        horizontal=True,
        label_visibility="collapsed",
    )
    if selected_theme != st.session_state.theme_name:
        st.session_state.theme_name = selected_theme
        st.rerun()

with top_right:
    mode_icon = "☀️" if st.session_state.dark_mode else "🌙"
    if st.button(mode_icon, use_container_width=True, help="Toggle Light / Dark"):
        st.session_state.dark_mode = not st.session_state.dark_mode
        st.rerun()

# Expressive header
st.markdown(
    """
    <div class="m3-badge">LINK → QR</div>
    <div class="m3-hero-title">Create<br><span>QR Code</span></div>
    """,
    unsafe_allow_html=True,
)

# Simple black-on-white QR code inside M3 Expressive hero stage
active_link = st.session_state.link.strip() or "https://android.com"
png_bytes = make_simple_qr_png(active_link)
b64_png = base64.b64encode(png_bytes).decode("ascii")
safe_link = html.escape(active_link)

st.markdown(
    f"""
    <div class="m3-qr-stage">
        <div class="m3-qr-frame">
            <img src="data:image/png;base64,{b64_png}" alt="QR Code" />
        </div>
        <div class="m3-link-pill">{safe_link}</div>
    </div>
    """,
    unsafe_allow_html=True,
)

# Link input
new_link = st.text_input(
    "Link",
    value=st.session_state.link,
    placeholder="Paste your link here...",
    label_visibility="collapsed",
)

# Floating-style action dock
col_gen, col_dl = st.columns([2, 1])
with col_gen:
    if st.button("✨ Generate", type="primary", use_container_width=True):
        cleaned = new_link.strip()
        if cleaned:
            st.session_state.link = cleaned
            st.rerun()
        else:
            st.toast("Paste or type a link first")

with col_dl:
    st.download_button(
        label="⬇ PNG",
        data=png_bytes,
        file_name="qr-link.png",
        mime="image/png",
        use_container_width=True,
    )
