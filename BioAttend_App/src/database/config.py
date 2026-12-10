import os
import streamlit as st
from supabase import create_client, Client

# Updated: check environment variables first (for Docker/HF Spaces), then fall back to st.secrets
SUPABASE_URL = os.getenv("SUPABASE_URL") or st.secrets["SUPABASE_URL"]
SUPABASE_KEY = os.getenv("SUPABASE_KEY") or st.secrets["SUPABASE_KEY"]

supabase: Client = create_client(
    SUPABASE_URL,
    SUPABASE_KEY
)
