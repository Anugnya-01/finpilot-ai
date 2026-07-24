"""
charts.py
All Plotly chart builders for the Financial Goal Planner dashboard:
SIP growth, inflation comparison, income allocation, scenario comparison,
and goal progress gauge.
"""

import plotly.graph_objects as go

from calculator import sip_future_value, required_monthly_sip
from utils import safe_float

# Finance-themed palette
COLOR_PRIMARY = "#2E86AB"    # blue
COLOR_SECONDARY = "#1B998B"  # green
COLOR_ACCENT = "#F5A623"     # amber
COLOR_DANGER = "#E74C3C"     # red
COLOR_LIGHT_BG = "#F4F9FF"
COLOR_TEXT = "#1F2937"

CHART_FONT = dict(family="Segoe UI, Arial, sans-serif", color=COLOR_TEXT)


def _base_layout(title: str, height: int = 380) -> dict:
    return dict(
        title=dict(text=title, font=dict(size=18, family=CHART_FONT["family"], color=CHART_FONT["color"])),
        font=CHART_FONT,
        plot_bgcolor="white",
        paper_bgcolor="white",
        margin=dict(l=40, r=30, t=60, b=70),
        height=height,
        legend=dict(orientation="h", yanchor="top", y=-0.18, xanchor="center", x=0.5),
    )


def sip_growth_chart(monthly_sip: float, annual_return: float, years: float) -> go.Figure:
    """Line chart showing how the SIP investment grows year over year."""
    monthly_sip = safe_float(monthly_sip)
    annual_return = safe_float(annual_return)
    years = int(max(safe_float(years), 1))

    year_points = list(range(0, years + 1))
    invested = [monthly_sip * 12 * y for y in year_points]
    value = [sip_future_value(monthly_sip, annual_return, y) for y in year_points]

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=year_points, y=invested, mode="lines", name="Total Invested",
        line=dict(color=COLOR_ACCENT, width=3, dash="dot"),
    ))
    fig.add_trace(go.Scatter(
        x=year_points, y=value, mode="lines", name="Investment Value",
        line=dict(color=COLOR_PRIMARY, width=3),
        fill="tonexty", fillcolor="rgba(46,134,171,0.12)",
    ))
    fig.update_layout(**_base_layout("SIP Growth Over Time"))
    fig.update_xaxes(title="Years", gridcolor="#EAEFF5")
    fig.update_yaxes(title="Amount (₹)", gridcolor="#EAEFF5")
    return fig


def inflation_comparison_chart(goal_amount: float, inflation_adjusted: float) -> go.Figure:
    """Bar chart comparing today's goal value vs inflation-adjusted future value."""
    goal_amount = safe_float(goal_amount)
    inflation_adjusted = safe_float(inflation_adjusted)

    fig = go.Figure(data=[
        go.Bar(
            x=["Today's Value", "Inflation-Adjusted Value"],
            y=[goal_amount, inflation_adjusted],
            marker_color=[COLOR_SECONDARY, COLOR_ACCENT],
            text=[f"₹{goal_amount:,.0f}", f"₹{inflation_adjusted:,.0f}"],
            textposition="outside",
            width=0.5,
        )
    ])
    fig.update_layout(**_base_layout("Inflation Impact on Your Goal", height=360))
    fig.update_yaxes(title="Amount (₹)", gridcolor="#EAEFF5")
    return fig


def income_allocation_pie(monthly_income: float, monthly_expenses: float, monthly_investment: float) -> go.Figure:
    """Pie chart dividing income into expenses, investment, and remaining savings."""
    monthly_income = safe_float(monthly_income)
    monthly_expenses = safe_float(monthly_expenses)
    monthly_investment = safe_float(monthly_investment)

    remaining = max(monthly_income - monthly_expenses - monthly_investment, 0)
    # If investment + expenses exceed income, cap investment for display purposes
    if monthly_expenses + monthly_investment > monthly_income:
        monthly_investment = max(monthly_income - monthly_expenses, 0)
        remaining = 0

    fig = go.Figure(data=[go.Pie(
        labels=["Expenses", "Investment", "Remaining Savings"],
        values=[monthly_expenses, monthly_investment, remaining],
        hole=0.5,
        marker=dict(
            colors=[COLOR_DANGER, COLOR_PRIMARY, COLOR_SECONDARY],
            line=dict(color="#FFFFFF", width=3),
        ),
        textinfo="label+percent",
        textfont=dict(color="#FFFFFF", size=13),
    )])
    layout = _base_layout("Monthly Income Allocation", height=380)
    layout["legend"] = dict(orientation="v", yanchor="middle", y=0.5, xanchor="left", x=1.02)
    layout["margin"] = dict(l=40, r=140, t=60, b=40)
    fig.update_layout(**layout)
    return fig


def scenario_comparison_chart(scenarios: dict) -> go.Figure:
    """Bar chart comparing required SIP at different assumed return rates."""
    labels = list(scenarios.keys())
    values = list(scenarios.values())

    fig = go.Figure(data=[
        go.Bar(
            x=labels, y=values,
            marker_color=COLOR_PRIMARY,
            text=[f"₹{v:,.0f}" for v in values],
            textposition="outside",
        )
    ])
    fig.update_layout(**_base_layout("Required Monthly SIP at Different Return Rates", height=360))
    fig.update_xaxes(title="Assumed Annual Return")
    fig.update_yaxes(title="Required Monthly SIP (₹)", gridcolor="#EAEFF5")
    return fig


def goal_progress_gauge(probability: float) -> go.Figure:
    """Gauge chart showing goal achievement probability."""
    probability = safe_float(probability)

    if probability >= 75:
        bar_color = COLOR_SECONDARY
    elif probability >= 50:
        bar_color = COLOR_PRIMARY
    elif probability >= 25:
        bar_color = COLOR_ACCENT
    else:
        bar_color = COLOR_DANGER

    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=probability,
        number={"suffix": "%", "font": {"size": 36}},
        title={"text": "Goal Achievement Probability", "font": {"size": 16}},
        gauge={
            "axis": {"range": [0, 100], "tickwidth": 1},
            "bar": {"color": bar_color, "thickness": 0.3},
            "bgcolor": "white",
            "borderwidth": 1,
            "bordercolor": "#EAEFF5",
            "steps": [
                {"range": [0, 25], "color": "#FDEDEC"},
                {"range": [25, 50], "color": "#FEF5E7"},
                {"range": [50, 75], "color": "#EAF5FB"},
                {"range": [75, 100], "color": "#E8F8F5"},
            ],
        },
    ))
    fig.update_layout(font=CHART_FONT, height=320, margin=dict(l=30, r=30, t=50, b=10),
                       paper_bgcolor="white")
    return fig