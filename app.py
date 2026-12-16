import uuid
import joblib
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Maternal Risk Screening Aid", page_icon="🩺")

model = joblib.load("model (1).joblib")

FEATURE_NAMES = ["Age", "SystolicBP", "DiastolicBP", "BS", "BodyTemp", "HeartRate"]
RAW_IMPORTANCES = getattr(model, "feature_importances_", None)
if RAW_IMPORTANCES is not None and len(RAW_IMPORTANCES) == len(FEATURE_NAMES):
    FEATURE_IMP = dict(zip(FEATURE_NAMES, RAW_IMPORTANCES))
else:
    FEATURE_IMP = {
        "BS": 0.40,
        "SystolicBP": 0.17,
        "Age": 0.13,
        "BodyTemp": 0.10,
        "DiastolicBP": 0.10,
        "HeartRate": 0.08,
    }

TEXT = {
    "English": {
        "title": "Maternal Risk Screening Aid",
        "disc": "Screening aid only. It does not diagnose and does not replace a nurse's or doctor's judgement.",
        "add": "Add a patient",
        "pid": "Patient number (no names)",
        "age": "Age (years)",
        "sys": "Systolic BP (mmHg)",
        "dia": "Diastolic BP (mmHg)",
        "bs": "Blood sugar (mmol/L)",
        "temp": "Temperature (°C)",
        "hr": "Heart rate (bpm)",
        "btn": "Add to queue",
        "queue": "Waiting room: most urgent first",
        "empty": "No patients yet. Add one above.",
        "m_total": "Waiting",
        "m_urgent": "Urgent",
        "m_watch": "Watch",
        "select_hint": "Click a row in the queue below to select a patient, then click 'Mark attended & remove'.",
        "no_selection": "Please select a patient row in the queue first.",
        "remove_attended": "Mark attended & remove",
        "clear": "Clear queue",
        "lvl": ["Lower concern", "WATCH", "URGENT"],
        "chance": "High-risk chance (%)",
        "c_pat": "Patient",
        "c_res": "Result",
        "c_age": "Age",
        "c_why": "Why",
        "e_order": "Systolic BP must be higher than diastolic BP. Please check the values.",
        "r_bp_hi": "Severe BP (>=160 systolic or >=110 diastolic)",
        "r_bp_lo": "Low systolic BP (<90 mmHg)",
        "r_hr": "Fast heart rate (>120 bpm)",
        "r_fever": "Fever (>=38.0 °C)",
        "r_ai": "AI",
        "w_urgent_ai": "AI >=40% urgent threshold",
        "w_watch_ai": "AI 20–39% watch threshold",
        "w_low_ai": "AI <20%",
        "w_rule_override": "flagged by clinical rule",
        "w_top_factors": "key model inputs",
        "f_bs_hi": "high blood sugar",
        "f_sys_hi": "elevated systolic BP",
        "f_dia_hi": "elevated diastolic BP",
        "f_age_hi": "older age",
        "f_temp_hi": "elevated temperature",
        "f_hr_hi": "elevated heart rate",
        "w_no_flag": "below AI & rule thresholds",
        "lowcare": "Lower concern never means safe.",
    },
    "isiZulu": {
        "title": "Isisiza Sokuhlola Ingozi Yomama",
        "disc": "Isisiza sokuhlola kuphela. Asenzi ukuxilonga futhi asithathi indawo yokwahlulela komhlengikazi noma kadokotela.",
        "add": "Faka isiguli",
        "pid": "Inombolo yesiguli (ngaphandle kwamagama)",
        "age": "Iminyaka (yobudala)",
        "sys": "Umfutho wegazi ophezulu (mmHg)",
        "dia": "Umfutho wegazi ophansi (mmHg)",
        "bs": "Ushukela egazini (mmol/L)",
        "temp": "Izinga lokushisa (°C)",
        "hr": "Ukushaya kwenhliziyo (ngomzuzu)",
        "btn": "Faka emgqeni",
        "queue": "Igumbi lokulinda: abaphuthumayo kuqala",
        "empty": "Azikho iziguli okwamanje. Faka esisodwa ngenhla.",
        "m_total": "Abalindile",
        "m_urgent": "Abaphuthumayo",
        "m_watch": "Qaphela",
        "select_hint": "Chofoza umugqa wesiguli ngezansi ukuze ukhethe, bese ucindezela 'Susa isiguli esesibhekiwe'.",
        "no_selection": "Sicela ukhethe umugqa wesiguli emgqeni kuqala.",
        "remove_attended": "Susa isiguli esesibhekiwe",
        "clear": "Sula umugqa",
        "lvl": ["Ukukhathazeka okuncane", "QAPHELA", "KUPHUTHUMA"],
        "chance": "Ithuba lengozi ephezulu (%)",
        "c_pat": "Isiguli",
        "c_res": "Umphumela",
        "c_age": "Iminyaka",
        "c_why": "Isizathu",
        "e_order": "Umfutho wegazi ophezulu kumele ube ngaphezulu kophansi. Sicela uhlole amanani.",
        "r_bp_hi": "Umfutho wegazi ophezulu kakhulu (>=160 noma >=110)",
        "r_bp_lo": "Umfutho wegazi ophansi kakhulu (<90 mmHg)",
        "r_hr": "Inhliziyo ishesha kakhulu (>120 bpm)",
        "r_fever": "Imfiva (>=38.0 °C)",
        "r_ai": "I-AI",
        "w_urgent_ai": "I-AI >=40% (kuphuthuma)",
        "w_watch_ai": "I-AI 20–39% (qaphela)",
        "w_low_ai": "I-AI <20%",
        "w_rule_override": "kukhushulwe umthetho wezokwelapha",
        "w_top_factors": "izimpawu ze-AI eziphezulu",
        "f_bs_hi": "ushukela ophezulu egazini",
        "f_sys_hi": "umfutho ophezulu (systolic)",
        "f_dia_hi": "umfutho ophezulu (diastolic)",
        "f_age_hi": "ubudala obukhudlwana",
        "f_temp_hi": "izinga lokushisa eliphezulu",
        "f_hr_hi": "ukushaya kwenhliziyo okuphezulu",
        "w_no_flag": "ngaphansi kwemingcele ye-AI nemithetho",
        "lowcare": "Ukukhathazeka okuncane akusho ukuphepha.",
    },
    "Afrikaans": {
        "title": "Hulpmiddel vir Moederrisiko-sifting",
        "disc": "Slegs 'n siftingshulpmiddel. Dit stel nie diagnoses nie en vervang nie 'n verpleegster of dokter se oordeel nie.",
        "add": "Voeg 'n pasiënt by",
        "pid": "Pasiëntnommer (geen name)",
        "age": "Ouderdom (jare)",
        "sys": "Sistoliese bloeddruk (mmHg)",
        "dia": "Diastoliese bloeddruk (mmHg)",
        "bs": "Bloedsuiker (mmol/L)",
        "temp": "Temperatuur (°C)",
        "hr": "Hartklop (slae per minuut)",
        "btn": "Voeg by tou",
        "queue": "Wagkamer: mees dringend eerste",
        "empty": "Nog geen pasiënte nie. Voeg een hierbo by.",
        "m_total": "Wag",
        "m_urgent": "Dringend",
        "m_watch": "Oplet",
        "select_hint": "Klik op 'n ry in die tou hieronder om 'n pasiënt te kies, en klik dan 'Merk as gehelp & verwyder'.",
        "no_selection": "Kies asseblief eers 'n pasiëntry in die tou.",
        "remove_attended": "Merk as gehelp & verwyder",
        "clear": "Maak tou leeg",
        "lvl": ["Laer kommer", "OPLET", "DRINGEND"],
        "chance": "Kans op hoë risiko (%)",
        "c_pat": "Pasiënt",
        "c_res": "Uitslag",
        "c_age": "Ouderdom",
        "c_why": "Rede",
        "e_order": "Sistoliese bloeddruk moet hoër wees as diastoliese bloeddruk. Kontroleer asseblief die waardes.",
        "r_bp_hi": "Ernstige bloeddruk (>=160 sistolies of >=110 diastolies)",
        "r_bp_lo": "Baie lae sistoliese bloeddruk (<90 mmHg)",
        "r_hr": "Baie vinnige hartklop (>120 bpm)",
        "r_fever": "Koors (>=38.0 °C)",
        "r_ai": "KI",
        "w_urgent_ai": "KI >=40% dringende drumpel",
        "w_watch_ai": "KI 20–39% oplet-drumpel",
        "w_low_ai": "KI <20%",
        "w_rule_override": "deur kliniese reël gemerk",
        "w_top_factors": "belangrike KI-insette",
        "f_bs_hi": "hoë bloedsuiker",
        "f_sys_hi": "verhoogde sistoliese BD",
        "f_dia_hi": "verhoogde diastoliese BD",
        "f_age_hi": "ouer ouderdom",
        "f_temp_hi": "verhoogde temperatuur",
        "f_hr_hi": "verhoogde hartklop",
        "w_no_flag": "onder KI- en reëldrempels",
        "lowcare": "Laer kommer beteken nooit veilig nie.",
    },
}

DOTS = ["🟢", "🟡", "🔴"]


def check_rules(sys_bp, dia, temp_c, hr):
    flags = []
    severe = sys_bp >= 160 or dia >= 110
    if severe:
        flags.append("r_bp_hi")
    if sys_bp < 90:
        flags.append("r_bp_lo")
    if hr > 120:
        flags.append("r_hr")
    if temp_c >= 38.0:
        flags.append("r_fever")
    return severe, flags


def final_level(p, severe, flags):
    if p >= 0.4 or severe:
        return 2
    if p >= 0.2 or flags:
        return 1
    return 0


def sort_queue(queue):
    return sorted(queue, key=lambda r: (r["lvl"], r["p"]), reverse=True)


def get_top_drivers(record, T, max_items=2):
    # Score each feature by model importance boosted when the patient's value sits above common baseline/cut-offs
    candidates = [
        ("BS", record["bs"] > 7.8, "f_bs_hi"),
        ("SystolicBP", record["sys_bp"] >= 130, "f_sys_hi"),
        ("DiastolicBP", record["dia_bp"] >= 85, "f_dia_hi"),
        ("Age", record["age"] >= 35, "f_age_hi"),
        ("BodyTemp", record["temp"] >= 37.5, "f_temp_hi"),
        ("HeartRate", record["hr"] >= 100, "f_hr_hi"),
    ]
    ranked = []
    for feat, elevated, label_key in candidates:
        imp = FEATURE_IMP.get(feat, 0.0)
        score = imp * (1.5 if elevated else 1.0)
        ranked.append((score, elevated, T[label_key]))
    ranked.sort(key=lambda x: x[0], reverse=True)

    elevated_labels = [lbl for _, elevated, lbl in ranked if elevated]
    if elevated_labels:
        return elevated_labels[:max_items]
    return [lbl for _, _, lbl in ranked[:max_items]]


def build_reason(record, T):
    parts = []
    pct = round(record["p"] * 100)

    # 1. Clinical danger-sign rules triggered
    rule_labels = [T[k] for k in record["flags"]]
    if rule_labels:
        parts.append(", ".join(rule_labels))

    # 2. AI probability & threshold status
    if record["p"] >= 0.4:
        parts.append(f"{T['r_ai']}: {pct}% ({T['w_urgent_ai']})")
    elif record["p"] >= 0.2:
        parts.append(f"{T['r_ai']}: {pct}% ({T['w_watch_ai']})")
    else:
        ai_note = f"{T['r_ai']}: {pct}% ({T['w_low_ai']})"
        if record["lvl"] >= 1 and rule_labels:
            ai_note = f"{ai_note}; {T['w_rule_override']}"
        parts.append(ai_note)

    # 3. Top contributing vitals / model features
    drivers = get_top_drivers(record, T)
    if drivers:
        parts.append(f"{T['w_top_factors']}: {', '.join(drivers)}")

    if record["lvl"] == 0 and not rule_labels and record["p"] < 0.2:
        parts.append(T["w_no_flag"])

    return " | ".join(parts)


lang = st.selectbox("Language / Ulimi / Taal", list(TEXT))
T = {**TEXT["English"], **TEXT[lang]}

st.title(T["title"])
st.warning(T["disc"])

if "queue" not in st.session_state:
    st.session_state.queue = []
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
            columns=FEATURE_NAMES,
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
                "sys_bp": sys_bp,
                "dia_bp": dia,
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
                T["c_why"]: build_reason(r, T),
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


