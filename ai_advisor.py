"""
ai_advisor.py
Generates personalized financial advice using the Groq API (Llama 3.3).
"""

import os
import streamlit as st

from dotenv import load_dotenv
from groq import Groq

from utils import format_currency

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY") or st.secrets.get("GROQ_API_KEY", "")

GROQ_MODEL = os.getenv("GROQ_MODEL") or st.secrets.get(
    "GROQ_MODEL", "openai/gpt-oss-120b"
)


class AIAdvisorError(Exception):
    """Raised when the Groq API call fails, with a user-friendly message."""
    pass


def _get_client() -> Groq:
    if not GROQ_API_KEY:
        raise AIAdvisorError(
            "Groq API key is missing. Please set GROQ_API_KEY in your .env file."
        )
    return Groq(api_key=GROQ_API_KEY)


def build_prompt(data: dict) -> str:
    """Construct the prompt sent to the AI model from plan data."""
    return f"""You are a professional, friendly financial advisor. Analyze the following
financial goal and give concise, actionable advice in under 250 words.

Goal: {data.get('goal_name')}
Goal Amount: {format_currency(data.get('goal_amount', 0))}
Time Horizon: {data.get('years')} years
Current Savings: {format_currency(data.get('current_savings', 0))}
Monthly Income: {format_currency(data.get('monthly_income', 0))}
Monthly Expenses: {format_currency(data.get('monthly_expenses', 0))}
Required Monthly SIP: {format_currency(data.get('monthly_sip', 0))}
Inflation Adjusted Goal: {format_currency(data.get('inflation_adjusted_goal', 0))}
Emergency Fund Target: {format_currency(data.get('emergency_fund', 0))}
Financial Health Score: {data.get('financial_health_score')}/100
Risk Profile: {data.get('risk_profile', 'Moderate')}

Structure your response with these short sections, using the exact headers below:
**Goal Summary**
**Is It Realistic?**
**Spending Improvements**
**Investment Advice**
**Potential Risks**
**Ways to Reach the Goal Faster**
**Emergency Fund Recommendation**
**Conclusion**

Keep the entire response under 250 words, direct, and actionable. Use ₹ for currency values.
"""


def get_financial_advice(data: dict) -> str:
    """
    Call the Groq API to generate financial advice based on the plan data.
    Raises AIAdvisorError on failure.
    """
    try:
        client = _get_client()
        prompt = build_prompt(data)

        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": "You are an expert, concise, and encouraging personal finance advisor.",
                },
                {"role": "user", "content": prompt},
            ],
            temperature=0.6,
            max_tokens=600,
        )

        advice = response.choices[0].message.content.strip()
        if not advice:
            raise AIAdvisorError("The AI advisor returned an empty response. Please try again.")
        return advice

    except AIAdvisorError:
        raise
    except Exception as e:
        msg = str(e)
        if "api_key" in msg.lower() or "authentication" in msg.lower():
            raise AIAdvisorError("Groq API authentication failed. Please check your API key.")
        if "rate limit" in msg.lower():
            raise AIAdvisorError("Groq API rate limit reached. Please try again in a moment.")
        raise AIAdvisorError(f"Could not generate AI advice: {msg}")
