"""
components.py
Shared UI building blocks reused across every page: global CSS injection
and the authenticated sidebar navigation.
"""

import streamlit as st

import auth

GLOBAL_CSS = """
<style>
    :root {
        --primary-blue: #0F4C81;
        --dark-blue: #0F4C81;
        --accent-blue: #3B82F6;
        --accent-green: #22C55E;
        --light-bg: #F8FAFC;
        --warn-amber: #F5A623;
        --danger-red: #E74C3C;
    }

    /* ---- Force light theme everywhere, overriding any OS/browser dark-mode ---- */
    html, body,
    .stApp,
    [data-testid="stAppViewContainer"],
    [data-testid="stHeader"],
    [data-testid="stMain"],
    section.main {
        background-color: var(--light-bg) !important;
        color: var(--dark-blue) !important;
        color-scheme: light !important;
    }

    /* All generic text: labels, paragraphs, markdown, captions */
    .stApp, .stApp p, .stApp label, .stApp span, .stApp div,
    [data-testid="stWidgetLabel"] p,
    [data-testid="stWidgetLabel"] label,
    [data-testid="stMarkdownContainer"] p,
    [data-testid="stCaptionContainer"],
    .stMarkdown, .stCaption, .stText {
        color: var(--dark-blue) !important;
    }

    h1, h2, h3, h4, h5, h6 {
        color: var(--dark-blue) !important;
    }

    /* ---- Text / number inputs: white background, dark readable text ---- */
    [data-testid="stTextInput"] input,
    [data-testid="stNumberInput"] input,
    [data-testid="stNumberInput"] div[data-baseweb="base-input"],
    [data-testid="stTextInput"] div[data-baseweb="base-input"],
    div[data-baseweb="input"],
    div[data-baseweb="base-input"],
    div[data-baseweb="select"] > div,
    div[data-baseweb="select"] div {
        background-color: #FFFFFF !important;
        color: var(--dark-blue) !important;
        border-color: #CBD9E5 !important;
    }

    [data-testid="stTextInput"] input,
    [data-testid="stNumberInput"] input,
    textarea {
        background-color: #FFFFFF !important;
        color: var(--dark-blue) !important;
        -webkit-text-fill-color: var(--dark-blue) !important;
        caret-color: var(--dark-blue) !important;
    }

    [data-testid="stTextInput"] input::placeholder,
    [data-testid="stNumberInput"] input::placeholder {
        color: #8FA3B8 !important;
    }

    [data-testid="stNumberInput"] button {
        background-color: #EAF2FA !important;
        color: var(--dark-blue) !important;
        border-color: #CBD9E5 !important;
    }

    [data-testid="stNumberInput"] button svg {
        fill: var(--dark-blue) !important;
    }

    /* Select / dropdown text and menu (menus render in a portal on <body>) */
    div[data-baseweb="select"] * {
        color: var(--dark-blue) !important;
    }
    ul[data-testid="stSelectboxVirtualDropdown"],
    div[data-baseweb="popover"],
    div[data-baseweb="menu"] {
        background-color: #FFFFFF !important;
        color-scheme: light !important;
    }
    ul[data-testid="stSelectboxVirtualDropdown"] li,
    div[data-baseweb="menu"] li,
    div[data-baseweb="menu"] * {
        color: var(--dark-blue) !important;
        background-color: #FFFFFF !important;
    }

    /* Select slider (Risk Profile) track/labels/thumb */
    div[data-testid="stSlider"],
    div[data-testid="stSlider"] * {
        color: var(--dark-blue) !important;
        color-scheme: light !important;
    }

    /* Password visibility toggle icon */
    [data-testid="stTextInput"] button svg {
        fill: var(--dark-blue) !important;
    }

    .fgp-card {
        background: white;
        border-radius: 16px;
        padding: 1.5rem 1.75rem;
        box-shadow: 0 2px 10px rgba(27, 73, 101, 0.08);
        border: 1px solid #E7EEF5;
        margin-bottom: 1rem;
    }

    .fgp-metric-card {
        background: white;
        border-radius: 14px;
        padding: 1.1rem 1.3rem;
        box-shadow: 0 2px 8px rgba(27, 73, 101, 0.06);
        border-left: 4px solid var(--primary-blue);
        height: 100%;
    }

    .fgp-metric-label {
        color: #6B7C93;
        font-size: 0.85rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.03em;
    }

    .fgp-metric-value {
        color: var(--dark-blue);
        font-size: 1.6rem;
        font-weight: 700;
        margin-top: 0.2rem;
    }

    .fgp-header { color: var(--dark-blue); font-weight: 700; }

    .fgp-badge {
        display: inline-block;
        padding: 0.25rem 0.85rem;
        border-radius: 999px;
        font-weight: 600;
        font-size: 0.85rem;
        color: white;
    }

    .fgp-advice-card {
        background: linear-gradient(135deg, #F4F9FF 0%, #E8F8F5 100%);
        border-radius: 16px;
        padding: 1.75rem;
        border: 1px solid #D6EAF0;
        margin-top: 1rem;
    }

    div[data-testid="stButton"] > button {
        border-radius: 10px;
        font-weight: 600;
        border: 1px solid #CBD9E5;
        color: var(--dark-blue);
        background-color: white;
    }

    div[data-testid="stButton"] > button[kind="primary"] {
        background-color: var(--primary-blue) !important;
        border-color: var(--primary-blue) !important;
        color: white !important;
    }
    div[data-testid="stButton"] > button[kind="primary"] p,
    div[data-testid="stButton"] > button[kind="primary"] span,
    div[data-testid="stButton"] > button[kind="primary"] div {
        color: #FFFFFF !important;
        font-weight: 600 !important;
        font-size: 15px !important;
    }

    div[data-testid="stButton"] > button[kind="primary"]:hover {
        background-color: var(--dark-blue) !important;
        border-color: var(--dark-blue) !important;
    }

    /* Secondary/default buttons: consistent dark-text styling */
    div[data-testid="stButton"] > button:not([kind="primary"]) p,
    div[data-testid="stButton"] > button:not([kind="primary"]) span,
    div[data-testid="stButton"] > button:not([kind="primary"]) div {
        color: var(--dark-blue) !important;
        font-weight: 600 !important;
        font-size: 15px !important;
    }

    /* Form submit buttons (e.g. Change Password) follow the same primary rule */
    div[data-testid="stFormSubmitButton"] > button[kind="primary"] {
        background-color: var(--primary-blue) !important;
        border-color: var(--primary-blue) !important;
    }
    div[data-testid="stFormSubmitButton"] > button[kind="primary"] p,
    div[data-testid="stFormSubmitButton"] > button[kind="primary"] span,
    div[data-testid="stFormSubmitButton"] > button[kind="primary"] div {
        color: #FFFFFF !important;
        font-weight: 600 !important;
        font-size: 15px !important;
    }

    div[data-testid="stForm"] {
        background: white;
        border-radius: 16px;
        padding: 2rem;
        box-shadow: 0 2px 12px rgba(27, 73, 101, 0.08);
    }

    /* ---- Consistent section spacing (replaces ad-hoc <br> spacers) ---- */
    .fgp-section-gap { margin-top: 2rem; margin-bottom: 0.5rem; }

    section[data-testid="stSidebar"] {
        background-color: var(--dark-blue);
    }
    section[data-testid="stSidebar"] * {
        color: white !important;
    }

    /* ---- Hide Streamlit's default auto-generated page list ---- */
    [data-testid="stSidebarNav"] {
        display: none !important;
    }

    /* ---- Sidebar nav buttons: white pill, clearly readable dark text ---- */
    section[data-testid="stSidebar"] div[data-testid="stButton"] > button {
        background-color: #FFFFFF !important;
        border: none !important;
        border-radius: 10px !important;
        display: flex !important;
        align-items: center !important;
        justify-content: flex-start !important;
        gap: 0.6rem;
        padding: 0.65rem 1rem !important;
        margin-bottom: 0.4rem;
    }
    section[data-testid="stSidebar"] div[data-testid="stButton"] > button p,
    section[data-testid="stSidebar"] div[data-testid="stButton"] > button span,
    section[data-testid="stSidebar"] div[data-testid="stButton"] > button div {
        color: #1F2937 !important;
        font-weight: 600 !important;
        font-size: 1rem !important;
    }
    section[data-testid="stSidebar"] div[data-testid="stButton"] > button:hover {
        background-color: #EAF2FA !important;
    }

    /* Equal-height metric cards: handled via .fgp-metric-card { height: 100%; }
       above — intentionally NOT forcing flex on every column, since that
       breaks Plotly's own responsive sizing (ResizeObserver) and causes
       charts placed in adjacent columns to overlap. */

    /* ---- Plan history cards: hover lift animation ---- */
    .fgp-plan-card {
        background: white;
        border-radius: 16px;
        padding: 1.5rem 1.75rem;
        box-shadow: 0 2px 10px rgba(15, 76, 129, 0.08);
        border: 1px solid #E7EEF5;
        margin-bottom: 1.1rem;
        transition: transform 0.15s ease, box-shadow 0.15s ease;
    }
    .fgp-plan-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 8px 22px rgba(15, 76, 129, 0.14);
    }

    /* Native st.container(border=True) restyled as a premium card */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        border-radius: 16px !important;
        border: 1px solid #E7EEF5 !important;
        box-shadow: 0 2px 10px rgba(15, 76, 129, 0.08);
        margin-bottom: 1.1rem;
        transition: transform 0.15s ease, box-shadow 0.15s ease;
    }
    div[data-testid="stVerticalBlockBorderWrapper"]:hover {
        transform: translateY(-3px);
        box-shadow: 0 8px 22px rgba(15, 76, 129, 0.14);
    }
</style>
"""


def inject_css():
    st.markdown(GLOBAL_CSS, unsafe_allow_html=True)


def sidebar():
    """Render the authenticated sidebar with navigation and logout."""
    with st.sidebar:
        st.markdown(f"### 👋 Welcome, {st.session_state.get('user_name', 'User')}")
        st.markdown("<div style='margin-bottom: 1.2rem;'></div>", unsafe_allow_html=True)

        if st.button("📊 Financial Dashboard", use_container_width=True):
            st.switch_page("pages/dashboard.py")
        if st.button("📜 Plan History", use_container_width=True):
            st.switch_page("pages/history.py")
        if st.button("👤 Profile", use_container_width=True):
            st.switch_page("pages/profile.py")

        st.markdown("<div style='margin-top: 3rem;'></div>", unsafe_allow_html=True)
        st.divider()
        if st.button("🚪 Logout", use_container_width=True):
            auth.logout()
            st.switch_page("pages/login.py")