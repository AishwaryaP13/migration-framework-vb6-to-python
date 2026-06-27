## Target (Python) — actual code

\`\`\`python
# app/pages/about.py
import streamlit as st

def render():
    st.image("assets/logo.png", width=200)
    st.markdown("**SKS Order Management** — v1.0")
    st.markdown("© Salmon King Seafood")
    if st.button("OK"):
        st.switch_page("app/pages/main.py")
\`\`\`