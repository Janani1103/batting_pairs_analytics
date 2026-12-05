import streamlit as st

BLUEPULSE_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
    color: #12345B;
}

/* Main Background */
.stApp {
    background-color: #F3F8FF;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background-color: #E3F0FF;
    border-right: 1px solid #D8E7F7;
}
[data-testid="stSidebar"] * {
    color: #12345B;
}

/* Active Sidebar Link */
[data-testid="stSidebarNav"] a[aria-current="page"] {
    background-color: #1769C2 !important;
    color: #FFFFFF !important;
    border-radius: 10px;
    font-weight: 600;
}
[data-testid="stSidebarNav"] a[aria-current="page"] span {
    color: #FFFFFF !important;
}

/* Primary Buttons */
.stButton > button {
    background-color: #1769C2;
    color: #FFFFFF;
    border: none;
    border-radius: 10px;
    font-weight: 600;
    padding: 0.55rem 1.25rem;
    transition: all 0.2s ease;
}
.stButton > button:hover {
    background-color: #12549C;
    color: #FFFFFF;
}

/* Download Buttons */
.stDownloadButton > button {
    background-color: #DCEEFF;
    color: #12345B;
    border: 1px solid #1769C2;
    border-radius: 10px;
    font-weight: 600;
}

/* Cards */
.bp-card {
    background-color: #FFFFFF;
    border: 1px solid #D8E7F7;
    border-radius: 14px;
    padding: 1.2rem 1.4rem;
    box-shadow: 0 2px 10px rgba(18, 52, 91, 0.04);
    margin-bottom: 1rem;
}
.bp-kpi-label {
    font-size: 0.8rem;
    font-weight: 600;
    color: #647A96;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    margin-bottom: 0.3rem;
}
.bp-kpi-value {
    font-size: 1.85rem;
    font-weight: 800;
    color: #12345B;
    line-height: 1.2;
}
.bp-kpi-sub {
    font-size: 0.82rem;
    color: #1769C2;
    font-weight: 500;
    margin-top: 0.25rem;
}
.bp-badge {
    background-color: #DCEEFF;
    color: #1769C2;
    padding: 0.25rem 0.7rem;
    border-radius: 999px;
    font-size: 0.78rem;
    font-weight: 700;
    display: inline-block;
}
.bp-header-box {
    background: linear-gradient(135deg, #1769C2 0%, #12345B 100%);
    color: #FFFFFF;
    border-radius: 16px;
    padding: 1.5rem 1.8rem;
    margin-bottom: 1.4rem;
}
.bp-header-box h1, .bp-header-box p {
    color: #FFFFFF !important;
    margin: 0;
}
</style>
"""


def apply_bluepulse_theme():
    st.markdown(BLUEPULSE_CSS, unsafe_allow_html=True)


def render_kpi_card(label: str, value: str, sub: str = ""):
    st.markdown(
        f"""
        <div class="bp-card">
            <div class="bp-kpi-label">{label}</div>
            <div class="bp-kpi-value">{value}</div>
            <div class="bp-kpi-sub">{sub}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_page_header(title: str, subtitle: str, badge: str = ""):
    badge_html = f'<span class="bp-badge" style="background:#DCEEFF;color:#12345B;margin-bottom:8px;">{badge}</span><br>' if badge else ""
    st.markdown(
        f"""
        <div class="bp-header-box">
            {badge_html}
            <h1 style="font-size:1.7rem;font-weight:800;">{title}</h1>
            <p style="font-size:0.95rem;opacity:0.9;margin-top:0.35rem;">{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
