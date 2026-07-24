"""
pages/view_plan.py
Detailed view of a single saved plan: all inputs, outputs, AI advice, charts,
and the ability to update and re-save the plan.
"""

import streamlit as st

import auth
import calculator
import charts
import database as db
from components import inject_css, sidebar
from database import DatabaseError
from utils import format_currency, format_date, health_score_label, validate_goal_form, safe_float

st.set_page_config(page_title="View Plan • Financial Goal Planner", page_icon="🔎", layout="wide")
auth.require_auth()
inject_css()
sidebar()

plan_id = st.session_state.get("selected_plan_id")

if not plan_id:
    st.warning("No plan selected.")
    if st.button("Back to Goal History"):
        st.switch_page("pages/history.py")
    st.stop()

try:
    plan = db.get_plan_by_id(plan_id, st.session_state["user_id"])
except DatabaseError as e:
    st.error(str(e))
    if st.button("Back to Goal History"):
        st.switch_page("pages/history.py")
    st.stop()

st.markdown(f"<h1 class='fgp-header'>🔎 {plan.get('goal_name', 'Plan Details')}</h1>", unsafe_allow_html=True)
st.caption(f"Created on {format_date(plan.get('created_at'))}")

if st.button("← Back to Goal History"):
    st.switch_page("pages/history.py")

st.markdown("### ✏️ Edit Plan Inputs")
with st.container(border=True):
    c1, c2, c3 = st.columns(3)
    with c1:
        goal_name = st.text_input("Goal Name", value=plan.get("goal_name", ""))
        goal_amount = st.number_input("Goal Amount (₹)", min_value=0.0, step=10000.0,
                                       value=safe_float(plan.get("goal_amount")))
    with c2:
        years = st.number_input("Target Years", min_value=0.0, step=1.0, value=safe_float(plan.get("years")))
        current_savings = st.number_input("Current Savings (₹)", min_value=0.0, step=5000.0,
                                           value=safe_float(plan.get("current_savings")))
    with c3:
        expected_return = st.number_input("Expected Annual Return (%)", min_value=0.0, max_value=50.0, step=0.5,
                                           value=safe_float(plan.get("expected_return")))
        inflation = st.number_input("Inflation Rate (%)", min_value=0.0, max_value=30.0, step=0.5, value=6.0)

    c4, c5 = st.columns(2)
    with c4:
        monthly_income = st.number_input("Monthly Income (₹)", min_value=0.0, step=1000.0,
                                          value=safe_float(plan.get("monthly_income")))
    with c5:
        monthly_expenses = st.number_input("Monthly Expenses (₹)", min_value=0.0, step=1000.0,
                                            value=safe_float(plan.get("monthly_expenses")))

    update_clicked = st.button("💾 Update & Save Changes", type="primary")

data = {
    "goal_name": goal_name, "goal_amount": goal_amount, "years": years,
    "current_savings": current_savings, "monthly_income": monthly_income,
    "monthly_expenses": monthly_expenses, "expected_return": expected_return,
    "current_monthly_investment": 0, "inflation": inflation,
}

results = calculator.calculate_all(data)

if update_clicked:
    errors = validate_goal_form(data)
    if errors:
        for e in errors:
            st.error(e)
    else:
        updates = {
            "goal_name": goal_name, "goal_amount": goal_amount, "years": years,
            "current_savings": current_savings, "monthly_income": monthly_income,
            "monthly_expenses": monthly_expenses, "expected_return": expected_return,
            "monthly_sip": results["monthly_sip"],
            "inflation_adjusted_goal": results["inflation_adjusted_goal"],
            "emergency_fund": results["emergency_fund"],
            "financial_health_score": results["financial_health_score"],
        }
        try:
            db.update_plan(plan_id, st.session_state["user_id"], updates)
            st.success("Plan updated successfully.")
            st.rerun()
        except DatabaseError as e:
            st.error(str(e))

st.markdown("### 📈 Outputs")
label, color = health_score_label(results["financial_health_score"])
m1, m2, m3, m4 = st.columns(4)
m1.markdown(f"<div class='fgp-metric-card'><div class='fgp-metric-label'>Monthly SIP</div>"
            f"<div class='fgp-metric-value'>{format_currency(results['monthly_sip'])}</div></div>", unsafe_allow_html=True)
m2.markdown(f"<div class='fgp-metric-card'><div class='fgp-metric-label'>Inflation-Adjusted Goal</div>"
            f"<div class='fgp-metric-value'>{format_currency(results['inflation_adjusted_goal'])}</div></div>", unsafe_allow_html=True)
m3.markdown(f"<div class='fgp-metric-card'><div class='fgp-metric-label'>Emergency Fund</div>"
            f"<div class='fgp-metric-value'>{format_currency(results['emergency_fund'])}</div></div>", unsafe_allow_html=True)
m4.markdown(f"<div class='fgp-metric-card'><div class='fgp-metric-label'>Health Score</div>"
            f"<div class='fgp-metric-value'>{results['financial_health_score']}/100 "
            f"<span class='fgp-badge' style='background:{color};'>{label}</span></div></div>", unsafe_allow_html=True)

st.markdown("### 📊 Charts")
col_a, col_b = st.columns(2)
with col_a:
    st.plotly_chart(charts.sip_growth_chart(results["monthly_sip"], expected_return, years), use_container_width=True)
with col_b:
    st.plotly_chart(charts.goal_progress_gauge(results["goal_probability"]), use_container_width=True)

if plan.get("ai_advice"):
    st.markdown("### 🤖 AI Advice (Saved)")
    st.markdown(f"<div class='fgp-advice-card'>{plan['ai_advice']}</div>", unsafe_allow_html=True)