"""Dashboard page: counts, alerts, upcoming doses and recent activity."""
from __future__ import annotations

import streamlit as st

from backend import pipeline, scheduler
from database import models
from frontend.components import (disclaimer_box, esc, footer, hero, metric, require_patient,
                                 row, section, severity_badge)
from utils.helpers import pretty_datetime, pretty_date


def render(user, patient) -> None:
    hero("Dashboard",
         "Everything recorded for %s, with the safety checks that have run so far."
         % (patient["name"] if patient else "your account"),
         eyebrow="Overview", icon="📊")
    disclaimer_box()
    if not require_patient(patient):
        footer()
        return

    scheduler.complete_finished_courses(patient["id"])
    data = pipeline.dashboard_metrics(patient["id"])

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        metric("Total prescriptions", data["total_prescriptions"],
               "%d active" % data["active_prescriptions"], icon="📋")
    with c2:
        metric("Current medications", data["current_medications"],
               "from active prescriptions", icon="💊", tone="mint")
    with c3:
        alerts = data["interaction_alerts"]
        metric("Interaction alerts", alerts,
               "%d report(s) with a high-concern finding" % data["high_alerts"],
               icon="🛡️", tone="rose" if data["high_alerts"] else "amber" if alerts else "")
    with c4:
        metric("Doses due (48h)", data["upcoming_doses"],
               "%s%% adherence this week" % data["adherence"]["adherence_percent"],
               icon="🗓️", tone="amber")

    left, right = st.columns([1.15, 1], gap="large")

    with left:
        section("Upcoming scheduled doses", eyebrow="Next 48 hours")
        if not data["upcoming"]:
            st.info(
                "No scheduled doses in the next 48 hours. A schedule is only created when the "
                "prescription states how many doses per day."
            )
        for slot in data["upcoming"]:
            note = ("" if slot["timing_specified"]
                    else " · exact clock time not specified in the prescription")
            row(
                "💊 %s <span class=\"mg-pill\">%s</span>"
                % (esc(slot["medication_name"]), esc(slot["dose_label"])),
                "%s · %s · %s%s"
                % (esc(slot.get("dose") or "dose as prescribed"), esc(pretty_date(slot["date"])),
                   esc(slot.get("frequency_text") or "frequency as written"), esc(note)),
            )

        section("Recent prescription activity", eyebrow="History")
        if not data["recent_prescriptions"]:
            st.info("No prescriptions saved yet. Use **Enter Prescription** to analyse one.")
        for rx in data["recent_prescriptions"]:
            meds = models.list_prescription_medications(rx["id"])
            names = ", ".join(filter(None, (m["medication_text"] for m in meds))) \
                or "no medications parsed"
            row(
                "Prescription #%s <span class=\"mg-pill\">%s</span>"
                % (esc(rx["id"]), esc(rx["status"])),
                "%s<br>Saved %s" % (esc(names), esc(pretty_datetime(rx["created_at"]))),
            )

    with right:
        section("Potential interaction alerts", eyebrow="Safety reports")
        if not data["recent_reports"]:
            st.info("No safety reports yet.")
        for report in data["recent_reports"]:
            row(
                severity_badge(report.get("highest_severity")),
                "%d finding(s) · report #%s<br>%s"
                % (report.get("finding_count") or 0, esc(report["id"]),
                   esc(pretty_datetime(report["created_at"]))),
            )

        section("Adherence this week", eyebrow="Last 7 days")
        history = data["adherence"]["history"]
        if any(day["scheduled"] for day in history):
            st.bar_chart(
                {day["date"][5:]: day["adherence_percent"] for day in history},
                height=220, color="#12a3b4",
            )
            st.caption(
                "%d of %d scheduled doses marked taken; %d marked missed."
                % (data["adherence"]["taken"], data["adherence"]["scheduled"],
                   data["adherence"]["missed"])
            )
        else:
            st.info("No doses scheduled in the last 7 days.")

        section("Profile summary", eyebrow="On file")
        allergies = models.list_allergies(patient["id"])
        conditions = models.list_conditions(patient["id"])
        allergy_html = "".join('<span class="mg-pill">⚠️ %s</span>' % esc(a["substance"])
                               for a in allergies) or \
            '<span style="font-size:.85rem;color:#5c7383">none recorded</span>'
        condition_html = "".join('<span class="mg-pill">🩺 %s</span>' % esc(c["condition_name"])
                                 for c in conditions) or \
            '<span style="font-size:.85rem;color:#5c7383">none recorded</span>'
        st.markdown(
            '<div class="mg-card">'
            '<div style="font-weight:700;font-size:1rem;color:#0f2537">%s</div>'
            '<div style="font-size:.82rem;color:#5c7383;margin-bottom:11px">%s · age %s%s</div>'
            '<div style="font-size:.76rem;font-weight:650;color:#5c7383;text-transform:uppercase;'
            'letter-spacing:.06em;margin-bottom:5px">Allergies</div><div>%s</div>'
            '<div style="font-size:.76rem;font-weight:650;color:#5c7383;text-transform:uppercase;'
            'letter-spacing:.06em;margin:9px 0 5px">Conditions</div><div>%s</div></div>'
            % (esc(patient["name"]), esc(patient.get("relationship") or "self"),
               esc(patient.get("age")) if patient.get("age") is not None else "not recorded",
               " · pregnancy recorded" if patient.get("is_pregnant") else "",
               allergy_html, condition_html),
            unsafe_allow_html=True,
        )
    footer()
