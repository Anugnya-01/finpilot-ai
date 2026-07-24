"""
pages/register.py
Registration screen for new users.
"""

import streamlit as st

import auth
from components import inject_css
from utils import is_valid_email, is_valid_password

st.set_page_config(page_title="Register • Financial Goal Planner", page_icon="💰", layout="centered")
auth.init_session_state()
inject_css()

if auth.is_authenticated():
    st.switch_page("pages/dashboard.py")

st.markdown(
    "<h1 class='fgp-header' style='text-align:center;'>💰 Create Your Account</h1>"
    "<p style='text-align:center; color:#6B7C93;'>Start planning your financial future today.</p>",
    unsafe_allow_html=True,
)

st.write("")

col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    with st.form("register_form"):
        st.subheader("Register")
        full_name = st.text_input("Full Name", placeholder="Jane Doe")
        email = st.text_input("Email", placeholder="you@example.com")
        password = st.text_input("Password", type="password", placeholder="At least 6 characters")
        confirm_password = st.text_input("Confirm Password", type="password", placeholder="Re-enter password")

        submitted = st.form_submit_button("Register", use_container_width=True, type="primary")

        if submitted:
            errors = []
            if not full_name or not full_name.strip():
                errors.append("Full name is required.")
            if not email or not is_valid_email(email):
                errors.append("Please enter a valid email address.")
            pw_ok, pw_msg = is_valid_password(password)
            if not pw_ok:
                errors.append(pw_msg)
            if password != confirm_password:
                errors.append("Passwords do not match.")

            if errors:
                for e in errors:
                    st.error(e)
            else:
                with st.spinner("Creating your account..."):
                    success, error = auth.register(full_name.strip(), email, password)
                if success:
                    st.success("Account created! Please check your email to verify (if required), then log in.")
                else:
                    st.error(error or "Registration failed. Please try again.")

    st.write("")
    st.markdown("<p style='text-align:center;'>Already have an account?</p>", unsafe_allow_html=True)
    if st.button("Back to Login", use_container_width=True):
        st.switch_page("pages/login.py")
