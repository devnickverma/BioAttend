import streamlit as st


def footer_home():
    st.markdown("""
        <div style="margin-top:2rem; display:flex; justify-content:center; align-items:center;">
            <p style="font-weight:600; color:#FFFFFF; margin:0; letter-spacing:0.01em;">
                BioAttend &bull; AI-Powered Biometric Attendance System
            </p>
        </div>
    """, unsafe_allow_html=True)


def footer_dashboard():
    st.markdown("""
        <div style="margin-top:2rem; display:flex; justify-content:center; align-items:center;">
            <p style="font-weight:600; color:#0F172A; margin:0; letter-spacing:0.01em;">
                BioAttend &bull; AI-Powered Biometric Attendance System
            </p>
        </div>
    """, unsafe_allow_html=True)
