"""Login and registration page."""
from __future__ import annotations

import streamlit as st

from database import models
from frontend.components import disclaimer_box, footer, inject_css
from utils.security import (log_info, sanitize_text, validate_email, validate_password,
                            validate_username)

FEATURE_STEPS = (
    ("📝", "Enter or scan the prescription",
     "Type it in plain language, or upload a photo or PDF and confirm the transcription."),
    ("🔬", "The parser structures every line",
     "Medicine, strength, dose, frequency, duration and route — anything missing is flagged, "
     "never guessed."),
    ("🛡️", "Five safety checks run",
     "Interactions, duplicate therapy, your allergies, your conditions and the dosage "
     "arithmetic — each finding cites its source."),
    ("💬", "Ask follow-up questions",
     "A chatbot answers from retrieved, cited material only; it never diagnoses or prescribes."),
)


def render() -> None:
    inject_css()
    left, spacer, right = st.columns([1.12, 0.06, 0.92])
    with left:
        st.markdown(
            '<div class="mg-hero" style="padding:30px 32px">'
            '<div class="eyebrow">Prescription intelligence</div>'
            '<h1>⚕️ MediGraph AI</h1>'
            '<p>From a handwritten script to a connected safety check — parsed, mapped into a '
            'medical knowledge graph, and checked against your own allergies and conditions.</p>'
            '</div>',
            unsafe_allow_html=True,
        )
        st.markdown(
            '<div class="mg-card">'
            '<h4>How it works</h4>'
            '<div style="display:grid;gap:12px;margin-top:4px">%s</div></div>'
            % "".join(
                '<div style="display:flex;gap:12px;align-items:flex-start">'
                '<div style="flex:0 0 32px;width:32px;height:32px;border-radius:10px;'
                'background:#f0fafc;border:1px solid #d9edf3;display:flex;align-items:center;'
                'justify-content:center;font-size:.95rem">%s</div>'
                '<div><div style="font-weight:650;font-size:.92rem;color:#0f2537">%s</div>'
                '<div style="font-size:.85rem;color:#5c7383;line-height:1.5">%s</div></div></div>'
                % step for step in FEATURE_STEPS
            ),
            unsafe_allow_html=True,
        )
        disclaimer_box()

    with right:
        st.markdown(
            '<div style="font-size:1.28rem;font-weight:730;color:#0f2537;letter-spacing:-.02em;'
            'margin:6px 0 2px">Welcome back</div>'
            '<div style="font-size:.88rem;color:#5c7383;margin-bottom:14px">'
            'Sign in to review a prescription, or create an account in a few seconds.</div>',
            unsafe_allow_html=True,
        )
        tab_login, tab_register = st.tabs(["Sign in", "Create an account"])

        with tab_login:
            with st.form("login_form"):
                username = st.text_input("Username", key="login_user")
                password = st.text_input("Password", type="password", key="login_pass")
                submitted = st.form_submit_button("Sign in", use_container_width=True)
            if submitted:
                user = models.authenticate(sanitize_text(username, 64), password or "")
                if user:
                    st.session_state.user = user
                    st.session_state.page = "Dashboard"
                    log_info("User signed in")
                    st.rerun()
                else:
                    st.error("Invalid username or password.")
            st.caption(
                "Demo account (created by `python seed_demo.py`): **demo** / **demo1234**"
            )

        with tab_register:
            with st.form("register_form"):
                new_user = st.text_input("Username", key="reg_user")
                full_name = st.text_input("Your name (optional)", key="reg_name")
                email = st.text_input("Email (optional)", key="reg_email")
                pw1 = st.text_input("Password", type="password", key="reg_pw1")
                pw2 = st.text_input("Confirm password", type="password", key="reg_pw2")
                agreed = st.checkbox(
                    "I understand MediGraph AI is an educational tool and does not replace a "
                    "doctor or pharmacist."
                )
                created = st.form_submit_button("Create account", use_container_width=True)
            if created:
                errors = []
                ok, msg = validate_username(new_user or "")
                if not ok:
                    errors.append(msg)
                ok, msg = validate_password(pw1 or "")
                if not ok:
                    errors.append(msg)
                if pw1 != pw2:
                    errors.append("The two passwords do not match.")
                ok, msg = validate_email(email or "")
                if not ok:
                    errors.append(msg)
                if not agreed:
                    errors.append("Please acknowledge the disclaimer.")
                if errors:
                    for error in errors:
                        st.error(error)
                else:
                    uid, err = models.create_user(
                        sanitize_text(new_user, 64), pw1,
                        sanitize_text(email, 120), sanitize_text(full_name, 120),
                    )
                    if err:
                        st.error(err)
                    else:
                        st.success("Account created. Signing you in…")
                        st.session_state.user = models.authenticate(new_user.strip(), pw1)
                        st.session_state.page = "Patient Profiles"
                        st.rerun()
            st.caption(
                "Passwords are stored as PBKDF2-HMAC-SHA256 hashes with a per-user random salt. "
                "Use dummy or anonymised data in this prototype."
            )
    footer()
