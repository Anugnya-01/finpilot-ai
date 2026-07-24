"""
app.py
Main entry point for the Financial Goal Planner. Handles page configuration,
global styling, and routes the user to Login or Dashboard based on auth state.
"""

import streamlit as st

from auth import init_session_state, is_authenticated
from components import inject_css

st.set_page_config(
    page_title="Financial Goal Planner",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="collapsed",
)

init_session_state()
inject_css()


def main():
    if is_authenticated():
        st.switch_page("pages/dashboard.py")
    else:
        st.switch_page("pages/login.py")


if __name__ == "__main__":
    main()
