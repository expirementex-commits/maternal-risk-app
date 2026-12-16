import uuid
import joblib
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Maternal Risk Screening Aid", page_icon="🩺")

model = joblib.load("model (1).joblib")

TEXT = {
    "English": dict(
        title="Maternal Risk Screening Aid",
        disc="Screening aid only. It does not diagnose and does not replace a nurse's or doctor's judgement.",
        add="Add a patient",
        pid="Patient number (no names)",
        age="Age (years)",
        sys="Systolic BP (mmHg)",
        dia="Diastolic BP (mmHg)",
        bs="Blood sugar (mmol/L)",
        temp="Temperature (°C)",
        hr="Heart rate (bpm)",
        btn="Add to queue",
        queue="Waiting room: most urgent first",
        empty="No patients yet. Add one above.",
        m_total="Waiting",
        m_urgent="Urgent",
        m_watch="Watch",
        select_hint="Click a row in the queue below to select a patient, then click 'Mark attended & remove'.",
        no_selection="Please select a patient row in the queue first.",
        m_total="Abalindile",
        m_urgent="Abaphuthumayo",
        m_watch="Qaphela",
        select_hint="Chofoza umugqa wesiguli ngezansi ukuze ukhethe, bese ucindezela 'Susa isiguli esesibhekiwe'.",
        no_selection="Sicela ukhethe umugqa wesiguli emgqeni kuqala.",
        m_total="Wag",
        m_urgent="Dringend",
        m_watch="Oplet",
        select_hint="Klik op 'n ry in die tou hieronder om 'n pasiënt te kies, en klik dan 'Merk as gehelp & verwyder'.",
        no_selection="Kies asseblief eers 'n pasiëntry in die tou.",
if "last_summary" not in st.session_state:
    st.session_state.last_summary = None

st.subheader(T["add"])
with st.form("add_patient_form", clear_on_submit=True):
    pid = st.text_input(T["pid"], value="P1")
    age = st.number_input(T["age"], min_value=10, max_value=60, value=25)
    sys_bp = st.number_input(T["sys"], min_value=60, max_value=200, value=120)
    dia = st.number_input(T["dia"], min_value=40, max_value=140, value=80)
    bs = st.number_input(T["bs"], min_value=3.0, max_value=25.0, value=7.0)
    temp = st.number_input(T["temp"], min_value=34.0, max_value=42.0, value=36.8)
    hr = st.number_input(T["hr"], min_value=40, max_value=160, value=80)
    submitted = st.form_submit_button(T["btn"])

if submitted:
    if sys_bp > dia:
        temp_f = temp * 9 / 5 + 32
        row = pd.DataFrame(
            [[age, sys_bp, dia, bs, temp_f, hr]],
            columns=["Age", "SystolicBP", "DiastolicBP", "BS", "BodyTemp", "HeartRate"],
        )
        p = float(model.predict_proba(row)[0][1])
        severe, flags = check_rules(sys_bp, dia, temp, hr)
        clean_pid = pid.strip() or "Unnamed"
        st.session_state.queue.append(
            {
                "uid": str(uuid.uuid4()),
                "pid": clean_pid,
                "p": p,
                "flags": flags,
                "lvl": final_level(p, severe, flags),
                "bp": f"{sys_bp}/{dia}",
                "bs": bs,
                "temp": temp,
                "hr": hr,
                "age": age,
            }
        )
        st.session_state.last_summary = (
            f"{clean_pid} | {sys_bp}/{dia} mmHg | {bs} mmol/L | {temp} °C | {hr} bpm | {age}"
        )
    else:
        st.error(T["e_order"])

if st.session_state.last_summary:
    st.caption(st.session_state.last_summary)

# TODO: Add future customisations here (e.g., extra clinical inputs, model comparison, or export/audit log)

st.subheader(T["queue"])
if st.session_state.queue:
    q = sort_queue(st.session_state.queue)

    m1, m2, m3 = st.columns(3)
    m1.metric(T["m_total"], len(q))
    m2.metric(T["m_urgent"], sum(1 for r in q if r["lvl"] == 2))
    m3.metric(T["m_watch"], sum(1 for r in q if r["lvl"] == 1))

    st.caption(T["select_hint"])

    rows = []
    for r in q:
        why = [T[k] for k in r["flags"]]
        if r["p"] >= 0.2:
            why.append(f"{T['r_ai']}: {round(r['p'] * 100)}%")
        rows.append(
            {
                T["c_pat"]: r["pid"],
                T["c_res"]: f"{DOTS[r['lvl']]} {T['lvl'][r['lvl']]}",
                T["chance"]: round(r["p"] * 100),
                "BP": r["bp"],
                "BS": r["bs"],
                "°C": r["temp"],
                "bpm": r["hr"],
                T["c_age"]: r["age"],
                T["c_why"]: ", ".join(why),
            }
        )

    event = st.dataframe(
        pd.DataFrame(rows),
        hide_index=True,
        on_select="rerun",
        selection_mode="single-row",
        key="queue_table",
    )

    selected_rows = event.selection.rows if event and event.selection else []

    col_att, col_clr = st.columns(2)
    with col_att:
        if st.button(T["remove_attended"]):
            if selected_rows:
                target_uid = q[selected_rows[0]]["uid"]
                st.session_state.queue = [r for r in st.session_state.queue if r["uid"] != target_uid]
                st.rerun()
            else:
                st.warning(T["no_selection"])
    with col_clr:
        if st.button(T["clear"]):
            st.session_state.queue = []
            st.rerun()

    st.caption(T["lowcare"])
else:
    st.info(T["empty"])

with st.expander("How it works (English)"):
    st.write(
        "A Random Forest model learned from 452 unique patient records. Danger-sign rules "
        "(severe blood pressure, very fast pulse, very low blood pressure, fever) raise the "
        "level whatever the AI score is. Screening aid only."
    )
