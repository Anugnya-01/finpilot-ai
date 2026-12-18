"""
database.py
Supabase client setup, authentication helpers, and CRUD operations for
financial plans. Every function is defensive about errors so the UI layer
can show friendly messages instead of crashing.
"""

import os
from datetime import datetime

import streamlit as st
from dotenv import load_dotenv
from supabase import create_client, Client

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL") or st.secrets.get("SUPABASE_URL", "")

SUPABASE_KEY = os.getenv("SUPABASE_KEY") or st.secrets.get("SUPABASE_KEY", "")

TABLE_NAME = "financial_plans"


def _sanitize_plan_payload(plan: dict) -> dict:
    """
    Coerce fields to types that are safe for Postgres regardless of whether
    the target column was created as integer or numeric. In particular,
    Streamlit's number_input always returns a float (e.g. 10.0), which
    Postgres rejects for an `integer` column ("10.0" is not a valid integer
    literal) — so we round `years` to a plain int here.
    """
    sanitized = dict(plan)
    if "years" in sanitized and sanitized["years"] is not None:
        try:
            sanitized["years"] = int(round(float(sanitized["years"])))
        except (TypeError, ValueError):
            pass
    return sanitized


@st.cache_resource
def get_client() -> Client:
    """Create (and cache) a single base Supabase client for the app's lifetime.

    NOTE: this client is shared across the whole server process (and
    therefore across users), so it must never be used directly for
    RLS-protected reads/writes. Use get_authed_client() instead, which
    attaches the current user's access token before every call.
    """
    if not SUPABASE_URL or not SUPABASE_KEY:
        raise RuntimeError(
            "Supabase credentials are missing. Please set SUPABASE_URL and "
            "SUPABASE_KEY in your .env file."
        )
    return create_client(SUPABASE_URL, SUPABASE_KEY)


def get_authed_client() -> Client:
    """
    Return the shared Supabase client with the CURRENT user's access token
    attached to the PostgREST layer, so Row Level Security policies like
    `auth.uid() = user_id` evaluate correctly for this request.

    This must be called fresh on every database operation (not cached),
    because st.cache_resource's client is shared across all users of the
    app process, and each Streamlit rerun needs to re-assert who "you" are.
    """
    client = get_client()
    session = st.session_state.get("session")
    if session and getattr(session, "access_token", None):
        client.postgrest.auth(session.access_token)
    return client


class DatabaseError(Exception):
    """Raised when a Supabase operation fails, with a user-friendly message."""
    pass


# ---------------------------------------------------------------------------
# Authentication
# ---------------------------------------------------------------------------

def sign_up(full_name: str, email: str, password: str) -> dict:
    """Register a new user via Supabase Auth and store their display name."""
    try:
        client = get_client()
        response = client.auth.sign_up(
            {
                "email": email,
                "password": password,
                "options": {"data": {"full_name": full_name}},
            }
        )
        if response.user is None:
            raise DatabaseError("Registration failed. Please try again.")
        return {"success": True, "user": response.user}
    except DatabaseError:
        raise
    except Exception as e:
        msg = str(e)
        if "already registered" in msg.lower() or "already exists" in msg.lower():
            raise DatabaseError("An account with this email already exists.")
        raise DatabaseError(f"Registration failed: {msg}")


def sign_in(email: str, password: str) -> dict:
    """Log in an existing user via Supabase Auth."""
    try:
        client = get_client()
        response = client.auth.sign_in_with_password({"email": email, "password": password})
        if response.user is None or response.session is None:
            raise DatabaseError("Invalid email or password.")
        return {
            "success": True,
            "user": response.user,
            "session": response.session,
        }
    except DatabaseError:
        raise
    except Exception as e:
        msg = str(e)
        if "invalid" in msg.lower() or "credentials" in msg.lower():
            raise DatabaseError("Invalid email or password.")
        raise DatabaseError(f"Login failed: {msg}")


def sign_out():
    """Log out the current user."""
    try:
        client = get_client()
        client.auth.sign_out()
    except Exception:
        # Sign-out failures are non-critical; session state is cleared regardless.
        pass


def change_password(new_password: str) -> dict:
    """Update the currently authenticated user's password."""
    try:
        client = get_authed_client()
        client.auth.update_user({"password": new_password})
        return {"success": True}
    except Exception as e:
        raise DatabaseError(f"Could not change password: {str(e)}")


def get_user_display_name(user) -> str:
    """Extract the display name from a Supabase user object, falling back to email."""
    try:
        meta = user.user_metadata or {}
        return meta.get("full_name") or user.email
    except Exception:
        return "User"


# ---------------------------------------------------------------------------
# Financial plans CRUD
# ---------------------------------------------------------------------------

def save_plan(user_id: str, plan: dict) -> dict:
    """Insert a new financial plan record for the given user."""
    try:
        client = get_authed_client()
        record = {**_sanitize_plan_payload(plan), "user_id": user_id, "created_at": datetime.utcnow().isoformat()}
        result = client.table(TABLE_NAME).insert(record).execute()
        if not result.data:
            raise DatabaseError("Could not save the plan. Please try again.")
        return {"success": True, "data": result.data[0]}
    except DatabaseError:
        raise
    except Exception as e:
        raise DatabaseError(f"Failed to save plan: {str(e)}")


def update_plan(plan_id: str, user_id: str, updates: dict) -> dict:
    """Update an existing financial plan, scoped to the owning user."""
    try:
        client = get_authed_client()
        result = (
            client.table(TABLE_NAME)
            .update(_sanitize_plan_payload(updates))
            .eq("id", plan_id)
            .eq("user_id", user_id)
            .execute()
        )
        if not result.data:
            raise DatabaseError("Could not update the plan. It may no longer exist.")
        return {"success": True, "data": result.data[0]}
    except DatabaseError:
        raise
    except Exception as e:
        raise DatabaseError(f"Failed to update plan: {str(e)}")


def get_plans(user_id: str) -> list:
    """Fetch all financial plans belonging to a user, newest first."""
    try:
        client = get_authed_client()
        result = (
            client.table(TABLE_NAME)
            .select("*")
            .eq("user_id", user_id)
            .order("created_at", desc=True)
            .execute()
        )
        return result.data or []
    except Exception as e:
        raise DatabaseError(f"Failed to load your plans: {str(e)}")


def get_plan_by_id(plan_id: str, user_id: str) -> dict:
    """Fetch a single plan by ID, scoped to the owning user."""
    try:
        client = get_authed_client()
        result = (
            client.table(TABLE_NAME)
            .select("*")
            .eq("id", plan_id)
            .eq("user_id", user_id)
            .execute()
        )
        if not result.data:
            raise DatabaseError("Plan not found.")
        return result.data[0]
    except DatabaseError:
        raise
    except Exception as e:
        raise DatabaseError(f"Failed to load plan: {str(e)}")


def delete_plan(plan_id: str, user_id: str) -> dict:
    """Delete a plan, scoped to the owning user."""
    try:
        client = get_authed_client()
        client.table(TABLE_NAME).delete().eq("id", plan_id).eq("user_id", user_id).execute()
        return {"success": True}
    except Exception as e:
        raise DatabaseError(f"Failed to delete plan: {str(e)}")


# ---------------------------------------------------------------------------
# SQL for setting up the table + Row Level Security (for README reference)
# ---------------------------------------------------------------------------

SETUP_SQL = """
create table if not exists financial_plans (
    id uuid primary key default gen_random_uuid(),
    user_id uuid not null references auth.users(id) on delete cascade,
    goal_name text not null,
    goal_amount numeric not null,
    years integer not null,
    current_savings numeric default 0,
    monthly_income numeric not null,
    monthly_expenses numeric default 0,
    expected_return numeric not null,
    monthly_sip numeric,
    inflation_adjusted_goal numeric,
    emergency_fund numeric,
    financial_health_score numeric,
    ai_advice text,
    created_at timestamptz default now()
);

alter table financial_plans enable row level security;

create policy "Users can view their own plans"
    on financial_plans for select
    using (auth.uid() = user_id);

create policy "Users can insert their own plans"
    on financial_plans for insert
    with check (auth.uid() = user_id);

create policy "Users can update their own plans"
    on financial_plans for update
    using (auth.uid() = user_id);

create policy "Users can delete their own plans"
    on financial_plans for delete
    using (auth.uid() = user_id);
"""