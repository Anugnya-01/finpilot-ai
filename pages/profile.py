"""
pages/profile.py
User profile page: shows name, email, total saved plans, join date, and
allows password change and logout.
"""

import streamlit as st

import auth
import database as db
from components import inject_css, sidebar
from database import DatabaseError
from utils import format_date, is_valid_password

st.set_page_config(page_title="Profile • Financial Goal Planner", page_icon="👤", layout="centered")
auth.require_auth()
inject_css()
sidebar()

st.markdown("<h1 class='fgp-header'>👤 Profile</h1>", unsafe_allow_html=True)

user = st.session_state.get("user")
joined = format_date(getattr(user, "created_at", None)) if user else "N/A"

try:
    plans = db.get_plans(st.session_state["user_id"])
    total_plans = len(plans)
except DatabaseError:
    total_plans = "N/A"

with st.container(border=True):
    c1, c2 = st.columns(2)
    with c1:
        st.markdown(f"**Name**  \n{st.session_state.get('user_name', 'N/A')}")
        st.markdown(f"**Email**  \n{st.session_state.get('user_email', 'N/A')}")
    with c2:
        st.markdown(f"**Total Saved Plans**  \n{total_plans}")
        st.markdown(f"**Date Joined**  \n{joined}")

st.markdown("### 🔒 Change Password")
with st.form("change_password_form"):
    new_password = st.text_input("New Password", type="password")
    confirm_password = st.text_input("Confirm New Password", type="password")
    submitted = st.form_submit_button("Change Password", type="primary")

    if submitted:
        ok, msg = is_valid_password(new_password)
        if not ok:
            st.error(msg)
        elif new_password != confirm_password:
            st.error("Passwords do not match.")
        else:
            try:
                with st.spinner("Updating password..."):
                    db.change_password(new_password)
                st.success("Password changed successfully.")
            except DatabaseError as e:
                st.error(str(e))

st.markdown("<div class='fgp-section-gap'></div>", unsafe_allow_html=True)
if st.button("🚪 Logout", use_container_width=True):
    auth.logout()
    st.switch_page("pages/login.py")