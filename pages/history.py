"""
pages/history.py
Goal History page: lists all saved plans with search, sort, view, and delete.
"""

import streamlit as st

import auth
import database as db
from components import inject_css, sidebar
from database import DatabaseError
from utils import format_currency, format_date, health_score_label

st.set_page_config(page_title="Goal History • Financial Goal Planner", page_icon="📜", layout="wide")
auth.require_auth()
inject_css()
sidebar()

st.markdown("<h1 class='fgp-header'>📜 Goal History</h1>", unsafe_allow_html=True)
st.caption("Browse, search, and manage all your saved financial plans.")

try:
    with st.spinner("Loading your plans..."):
        plans = db.get_plans(st.session_state["user_id"])
except DatabaseError as e:
    st.error(str(e))
    plans = []

if not plans:
    st.info("You haven't saved any plans yet. Head to the Dashboard to create your first goal!")
else:
    c1, c2 = st.columns([2, 1])
    with c1:
        search_query = st.text_input("🔍 Search by goal name", placeholder="e.g. Retirement")
    with c2:
        sort_option = st.selectbox("Sort by", ["Newest", "Oldest", "Highest Goal", "Lowest Goal"])

    filtered = plans
    if search_query:
        filtered = [p for p in filtered if search_query.lower() in (p.get("goal_name") or "").lower()]

    if sort_option == "Newest":
        filtered = sorted(filtered, key=lambda p: p.get("created_at") or "", reverse=True)
    elif sort_option == "Oldest":
        filtered = sorted(filtered, key=lambda p: p.get("created_at") or "")
    elif sort_option == "Highest Goal":
        filtered = sorted(filtered, key=lambda p: p.get("goal_amount") or 0, reverse=True)
    elif sort_option == "Lowest Goal":
        filtered = sorted(filtered, key=lambda p: p.get("goal_amount") or 0)

    st.markdown(f"**{len(filtered)}** plan(s) found")

    if "confirm_delete_id" not in st.session_state:
        st.session_state["confirm_delete_id"] = None

    for plan in filtered:
        label, color = health_score_label(plan.get("financial_health_score", 0))
        with st.container(border=True):
            cols = st.columns([3, 2, 2, 2, 2])
            cols[0].markdown(f"**{plan.get('goal_name', 'Untitled Goal')}**")
            cols[1].markdown(f"🎯 {format_currency(plan.get('goal_amount', 0))}")
            cols[2].markdown(f"📅 {format_date(plan.get('created_at'))}")
            cols[3].markdown(f"💸 SIP: {format_currency(plan.get('monthly_sip', 0))}")
            cols[4].markdown(
                f"<span class='fgp-badge' style='background:{color};'>{label} "
                f"({plan.get('financial_health_score', 0)})</span>",
                unsafe_allow_html=True,
            )

            b1, b2, b3, _ = st.columns([1, 1, 1, 3])
            if b1.button("View", key=f"view_{plan['id']}", use_container_width=True):
                st.session_state["selected_plan_id"] = plan["id"]
                st.switch_page("pages/view_plan.py")
            if b2.button("Edit", key=f"edit_{plan['id']}", use_container_width=True):
                st.session_state["selected_plan_id"] = plan["id"]
                st.switch_page("pages/view_plan.py")
            if b3.button("Delete", key=f"delete_{plan['id']}", use_container_width=True):
                st.session_state["confirm_delete_id"] = plan["id"]

            if st.session_state["confirm_delete_id"] == plan["id"]:
                st.warning(f"Are you sure you want to delete **{plan.get('goal_name')}**? This cannot be undone.")
                cc1, cc2 = st.columns(2)
                if cc1.button("Yes, delete", key=f"confirm_del_{plan['id']}", type="primary"):
                    try:
                        db.delete_plan(plan["id"], st.session_state["user_id"])
                        st.session_state["confirm_delete_id"] = None
                        st.success("Plan deleted.")
                        st.rerun()
                    except DatabaseError as e:
                        st.error(str(e))
                if cc2.button("Cancel", key=f"cancel_del_{plan['id']}"):
                    st.session_state["confirm_delete_id"] = None
                    st.rerun()