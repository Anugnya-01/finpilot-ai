"""
auth.py
Session state management for authentication. Wraps database.py's Supabase
auth calls and keeps Streamlit's session_state in sync.
"""

import streamlit as st

import database as db
from database import DatabaseError


def init_session_state():
    """Ensure all auth-related session_state keys exist."""
    defaults = {
        "authenticated": False,
        "user": None,
        "user_id": None,
        "user_name": None,
        "user_email": None,
        "session": None,
        "page": "login",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def is_authenticated() -> bool:
    return bool(st.session_state.get("authenticated"))


def login(email: str, password: str) -> tuple[bool, str]:
    """Attempt to log a user in. Returns (success, error_message)."""
    try:
        result = db.sign_in(email, password)
        user = result["user"]
        st.session_state["authenticated"] = True
        st.session_state["user"] = user
        st.session_state["user_id"] = user.id
        st.session_state["user_name"] = db.get_user_display_name(user)
        st.session_state["user_email"] = user.email
        st.session_state["session"] = result["session"]
        return True, ""
    except DatabaseError as e:
        return False, str(e)
    except Exception as e:
        return False, f"Unexpected error during login: {str(e)}"


def register(full_name: str, email: str, password: str) -> tuple[bool, str]:
    """Attempt to register a new user. Returns (success, error_message)."""
    try:
        db.sign_up(full_name, email, password)
        return True, ""
    except DatabaseError as e:
        return False, str(e)
    except Exception as e:
        return False, f"Unexpected error during registration: {str(e)}"


def logout():
    """Log the current user out and reset session state."""
    db.sign_out()
    for key in [
        "authenticated", "user", "user_id", "user_name",
        "user_email", "session",
    ]:
        st.session_state[key] = None
    st.session_state["authenticated"] = False
    st.session_state["page"] = "login"


def require_auth():
    """Guard for protected pages: redirect to login if not authenticated."""
    init_session_state()
    if not is_authenticated():
        st.warning("Please log in to access this page.")
        st.stop()
