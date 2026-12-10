import streamlit as st


def style_background_home():
    st.markdown(
        "<style>"
        ".stApp { background: #0F4C5C !important; }"
        '.stApp div[data-testid="stColumn"] { '
        "background-color: #FFFFFF !important; "
        "border: 1px solid #CBD5E1 !important; "
        "padding: 2.5rem !important; "
        "border-radius: 5rem !important; "
        "}"
        "</style>",
        unsafe_allow_html=True,
    )


def style_background_dashboard():
    st.markdown(
        "<style>.stApp { background: #F1F5F9 !important; }</style>",
        unsafe_allow_html=True,
    )


def style_base_layout():
    st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

/* Hide Top Bar of streamlit */
#MainMenu, footer, header {
    visibility: hidden;
}

.block-container {
    padding-top: 1.5rem !important;
}

html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
}

h1 {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
    font-size: 2.5rem !important;
    font-weight: 700 !important;
    letter-spacing: -0.02em !important;
    line-height: 1.15 !important;
    margin-bottom: 0.25rem !important;
    color: #0F172A;
}

h2 {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
    font-size: 1.75rem !important;
    font-weight: 700 !important;
    letter-spacing: -0.02em !important;
    line-height: 1.2 !important;
    margin-bottom: 0.25rem !important;
    color: #0F172A;
}

h3, h4 {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
    font-weight: 600 !important;
    letter-spacing: -0.01em !important;
    color: #0F172A;
}

p {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    color: #0F172A;
}

button {
    border-radius: 1.5rem !important;
    background-color: #0D9488 !important;
    color: #FFFFFF !important;
    padding: 10px 20px !important;
    border: none !important;
    transition: transform 0.25s ease-in-out, background-color 0.2s ease !important;
}

button:hover {
    background-color: #0F766E !important;
    transform: scale(1.05);
}

button[kind="secondary"] {
    border-radius: 1.5rem !important;
    background-color: #E11D48 !important;
    color: #FFFFFF !important;
    padding: 10px 20px !important;
    border: none !important;
    transition: transform 0.25s ease-in-out, background-color 0.2s ease !important;
}

button[kind="secondary"]:hover {
    background-color: #BE123C !important;
    transform: scale(1.05);
}

button[kind="tertiary"] {
    border-radius: 1.5rem !important;
    background-color: #1E293B !important;
    color: #FFFFFF !important;
    padding: 10px 20px !important;
    border: none !important;
    transition: transform 0.25s ease-in-out, background-color 0.2s ease !important;
}

button[kind="tertiary"]:hover {
    background-color: #0F172A !important;
    transform: scale(1.05);
}

button *, button p, button span {
    color: #FFFFFF !important;
}
</style>
""", unsafe_allow_html=True)
