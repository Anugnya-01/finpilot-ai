"""
pages/dashboard.py
The main dashboard: goal input form, financial calculations, charts,
AI advisor, and save-plan functionality.
"""

import streamlit as st

import auth
import calculator
import charts
import database as db
from ai_advisor import get_financial_advice, AIAdvisorError
from components import inject_css, sidebar
from database import DatabaseError
from utils import format_currency, format_percent, health_score_label, validate_goal_form, safe_float

st.set_page_config(page_title="Dashboard • Financial Goal Planner", page_icon="📊", layout="wide")
auth.require_auth()
inject_css()
sidebar()

st.markdown("<h1 class='fgp-header'>📊 Your Financial Dashboard</h1>", unsafe_allow_html=True)
st.caption("Enter your goal details below and click Calculate to see your personalized plan.")

if "calc_results" not in st.session_state:
    st.session_state["calc_results"] = None
if "form_inputs" not in st.session_state:
    st.session_state["form_inputs"] = {}

with st.container(border=True):
    st.subheader("🎯 Goal Details")

    c1, c2, c3 = st.columns(3)
    with c1:
        goal_name = st.text_input("Goal Name", value=st.session_state["form_inputs"].get("goal_name", ""),
                                   placeholder="e.g. Retirement, House, Child's Education")
        goal_amount = st.number_input("Goal Amount (₹)", min_value=0.0, step=10000.0,
                                       value=safe_float(st.session_state["form_inputs"].get("goal_amount", 1000000.0)))
    with c2:
        years = st.number_input("Target Years", min_value=0.0, step=1.0,
                                 value=safe_float(st.session_state["form_inputs"].get("years", 10.0)))
        current_savings = st.number_input("Current Savings (₹)", min_value=0.0, step=5000.0,
                                           value=safe_float(st.session_state["form_inputs"].get("current_savings", 0.0)))
    with c3:
        expected_return = st.number_input("Expected Annual Return (%)", min_value=0.0, max_value=50.0, step=0.5,
                                           value=safe_float(st.session_state["form_inputs"].get("expected_return", 12.0)))
        inflation = st.number_input("Inflation Rate (%)", min_value=0.0, max_value=30.0, step=0.5,
                                     value=safe_float(st.session_state["form_inputs"].get("inflation", 6.0)))

    st.markdown("<div class='fgp-section-gap'></div>", unsafe_allow_html=True)
    c4, c5, c6 = st.columns(3)
    with c4:
        monthly_income = st.number_input("Monthly Income (₹)", min_value=0.0, step=1000.0,
                                          value=safe_float(st.session_state["form_inputs"].get("monthly_income", 50000.0)))
    with c5:
        monthly_expenses = st.number_input("Monthly Expenses (₹)", min_value=0.0, step=1000.0,
                                            value=safe_float(st.session_state["form_inputs"].get("monthly_expenses", 30000.0)))
    with c6:
        current_monthly_investment = st.number_input("Current Monthly Investment (Optional, ₹)", min_value=0.0, step=500.0,
                                                       value=safe_float(st.session_state["form_inputs"].get("current_monthly_investment", 0.0)))

    risk_profile = st.select_slider("Risk Profile", options=["Conservative", "Moderate", "Aggressive"],
                                     value=st.session_state["form_inputs"].get("risk_profile", "Moderate"))

    b1, b2, b3 = st.columns([1, 1, 1])
    calculate_clicked = b1.button("🧮 Calculate", use_container_width=True, type="primary")
    save_clicked = b2.button("💾 Save Plan", use_container_width=True)
    reset_clicked = b3.button("♻️ Reset", use_container_width=True)

if reset_clicked:
    st.session_state["form_inputs"] = {}
    st.session_state["calc_results"] = None
    st.rerun()

form_data = {
    "goal_name": goal_name,
    "goal_amount": goal_amount,
    "years": years,
    "current_savings": current_savings,
    "monthly_income": monthly_income,
    "monthly_expenses": monthly_expenses,
    "expected_return": expected_return,
    "current_monthly_investment": current_monthly_investment,
    "inflation": inflation,
    "risk_profile": risk_profile,
}

if calculate_clicked:
    errors = validate_goal_form(form_data)
    if errors:
        for e in errors:
            st.error(e)
    else:
        with st.spinner("Crunching the numbers..."):
            results = calculator.calculate_all(form_data)
        st.session_state["form_inputs"] = form_data
        st.session_state["calc_results"] = results
        st.success("Calculation complete!")

# ---------------------------------------------------------------------------
# Results
# ---------------------------------------------------------------------------
results = st.session_state.get("calc_results")

if results:
    data = st.session_state["form_inputs"]

    st.markdown("### 📈 Results")

    label, color = health_score_label(results["financial_health_score"])
    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.markdown(
            f"<div class='fgp-metric-card'><div class='fgp-metric-label'>Required Monthly SIP</div>"
            f"<div class='fgp-metric-value'>{format_currency(results['monthly_sip'])}</div></div>",
            unsafe_allow_html=True,
        )
    with m2:
        st.markdown(
            f"<div class='fgp-metric-card'><div class='fgp-metric-label'>Inflation-Adjusted Goal</div>"
            f"<div class='fgp-metric-value'>{format_currency(results['inflation_adjusted_goal'])}</div></div>",
            unsafe_allow_html=True,
        )
    with m3:
        st.markdown(
            f"<div class='fgp-metric-card'><div class='fgp-metric-label'>Emergency Fund Target</div>"
            f"<div class='fgp-metric-value'>{format_currency(results['emergency_fund'])}</div></div>",
            unsafe_allow_html=True,
        )
    with m4:
        st.markdown(
            f"<div class='fgp-metric-card'><div class='fgp-metric-label'>Financial Health Score</div>"
            f"<div class='fgp-metric-value'>{results['financial_health_score']}/100 "
            f"<span class='fgp-badge' style='background:{color};'>{label}</span></div></div>",
            unsafe_allow_html=True,
        )

    st.markdown("<div class='fgp-section-gap'></div>", unsafe_allow_html=True)
    n1, n2 = st.columns(2)
    with n1:
        st.metric("Savings Rate", format_percent(results["savings_rate"]))
    with n2:
        st.metric("Disposable Monthly Income", format_currency(results["disposable_income"]))

    st.markdown("### 📊 Visual Insights")

    col_a, col_b = st.columns(2)
    with col_a:
        st.plotly_chart(
            charts.sip_growth_chart(results["monthly_sip"], data["expected_return"], data["years"]),
            use_container_width=True,
        )
    with col_b:
        st.plotly_chart(
            charts.inflation_comparison_chart(data["goal_amount"], results["inflation_adjusted_goal"]),
            use_container_width=True,
        )

    col_c, col_d = st.columns(2)
    with col_c:
        st.plotly_chart(
            charts.income_allocation_pie(data["monthly_income"], data["monthly_expenses"], results["monthly_sip"]),
            use_container_width=True,
        )
    with col_d:
        st.plotly_chart(charts.goal_progress_gauge(results["goal_probability"]), use_container_width=True)

    st.plotly_chart(charts.scenario_comparison_chart(results["scenarios"]), use_container_width=True)

    # -----------------------------------------------------------------
    # AI Advisor
    # -----------------------------------------------------------------
    st.markdown("### 🤖 AI Financial Advisor")

    if st.button("Get AI Advice"):
        advice_payload = {**data, **results}
        try:
            with st.spinner("Consulting the AI advisor..."):
                advice = get_financial_advice(advice_payload)
            st.session_state["ai_advice"] = advice
        except AIAdvisorError as e:
            st.error(str(e))

    if st.session_state.get("ai_advice"):
        st.markdown(
            f"<div class='fgp-advice-card'>{st.session_state['ai_advice']}</div>",
            unsafe_allow_html=True,
        )

    # -----------------------------------------------------------------
    # Save plan
    # -----------------------------------------------------------------
    if save_clicked:
        errors = validate_goal_form(data)
        if errors:
            for e in errors:
                st.error(e)
        else:
            record = {
                "goal_name": data["goal_name"],
                "goal_amount": data["goal_amount"],
                "years": data["years"],
                "current_savings": data["current_savings"],
                "monthly_income": data["monthly_income"],
                "monthly_expenses": data["monthly_expenses"],
                "expected_return": data["expected_return"],
                "monthly_sip": results["monthly_sip"],
                "inflation_adjusted_goal": results["inflation_adjusted_goal"],
                "emergency_fund": results["emergency_fund"],
                "financial_health_score": results["financial_health_score"],
                "ai_advice": st.session_state.get("ai_advice", ""),
            }
            try:
                with st.spinner("Saving your plan..."):
                    db.save_plan(st.session_state["user_id"], record)
                st.success("Plan saved successfully.")
            except DatabaseError as e:
                st.error(str(e))
else:
    st.info("Fill in your goal details above and click **Calculate** to see your personalized financial plan.")