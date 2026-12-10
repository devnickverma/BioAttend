import streamlit as st


def _bioattend_svg(stroke_color: str, size: int = 40) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
        f'viewBox="0 0 24 24" fill="none" stroke="{stroke_color}" stroke-width="2" '
        f'stroke-linecap="round" stroke-linejoin="round" style="flex-shrink:0;" aria-hidden="true">'
        '<path d="M3 7V5a2 2 0 0 1 2-2h2" />'
        '<path d="M17 3h2a2 2 0 0 1 2 2v2" />'
        '<path d="M21 17v2a2 2 0 0 1-2 2h-2" />'
        '<path d="M7 21H5a2 2 0 0 1-2-2v-2" />'
        '<path d="M8 14s1.5 2 4 2 4-2 4-2" />'
        '<path d="M9 9h.01" />'
        '<path d="M15 9h.01" />'
        '</svg>'
    )


def header_home():
    icon_svg = _bioattend_svg("#FFFFFF", size=60)
    html = (
        '<div style="display:flex; flex-direction:column; align-items:center; justify-content:center; '
        'gap:12px; margin:30px 0;">'
        f'{icon_svg}'
        '<h1 style="text-align:center; color:#FFFFFF; margin:0; letter-spacing:-0.02em;">BioAttend</h1>'
        '</div>'
    )
    st.markdown(html, unsafe_allow_html=True)


def header_dashboard():
    icon_svg = _bioattend_svg("#0D9488", size=34)
    html = (
        '<div style="display:inline-flex; align-items:center; gap:10px; margin:0 0 10px 0;">'
        f'{icon_svg}'
        '<span style="font-family:\'Inter\', -apple-system, BlinkMacSystemFont, \'Segoe UI\', sans-serif; '
        'font-size:1.75rem; font-weight:700; color:#0F172A; letter-spacing:-0.02em; line-height:1.1;">'
        'BioAttend</span>'
        '</div>'
    )
    st.markdown(html, unsafe_allow_html=True)
