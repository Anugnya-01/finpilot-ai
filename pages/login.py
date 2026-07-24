"""
pages/login.py
Login screen. Redirects to Dashboard automatically if already authenticated.
"""

import streamlit as st

import auth
from components import inject_css
from utils import is_valid_email

st.set_page_config(page_title="Login • Financial Goal Planner", page_icon="💰", layout="centered")
auth.init_session_state()
inject_css()

if auth.is_authenticated():
    st.switch_page("pages/dashboard.py")

st.markdown(
    "<h1 class='fgp-header' style='text-align:center;'>💰 Financial Goal Planner</h1>"
    "<p style='text-align:center; color:#6B7C93;'>Plan smarter. Save faster. Reach your goals.</p>",
    unsafe_allow_html=True,
)

st.write("")

col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    with st.form("login_form"):
        st.subheader("Login")
        email = st.text_input("Email", placeholder="you@example.com")
        password = st.text_input("Password", type="password", placeholder="••••••••")

        submitted = st.form_submit_button("Login", use_container_width=True, type="primary")

        if submitted:
            if not email or not password:
                st.error("Please enter both email and password.")
            elif not is_valid_email(email):
                st.error("Please enter a valid email address.")
            else:
                with st.spinner("Logging you in..."):
                    success, error = auth.login(email, password)
                if success:
                    st.success("Login successful! Redirecting...")
                    st.switch_page("pages/dashboard.py")
                else:
                    st.error(error or "Invalid email or password.")

    st.write("")
    st.markdown("<p style='text-align:center;'>Don't have an account?</p>", unsafe_allow_html=True)
    if st.button("Register", use_container_width=True):
        st.switch_page("pages/register.py")
