import uuid
import joblib
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Maternal Risk Screening Aid", page_icon="🩺")

st.markdown(
    """
    <style>
        .stApp {
            background-color: #0b1117;
            color: #e6edf3;
        }
        [data-testid="stHeader"] {
            background-color: rgba(11, 17, 23, 0.85);
        }
        [data-testid="stForm"] {
            background-color: #111a24;
            border: 1px solid #1f2d3d;
            border-radius: 10px;
            padding: 1rem;
        }
        [data-testid="stMetric"] {
            background-color: #111a24;
            border: 1px solid #1f2d3d;
            border-radius: 8px;
            padding: 0.65rem 0.85rem;
        }
        .stButton > button,
        [data-testid="stFormSubmitButton"] > button {
            background-color: #13293d;
            color: #e6edf3;
            border: 1px solid #2b4c65;
            border-radius: 8px;
        }
        .stButton > button:hover,
        [data-testid="stFormSubmitButton"] > button:hover {
            background-color: #1b3b57;
            border-color: #3d6b8e;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

model = joblib.load("model (1).joblib")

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
        "r_bp_hi": "Severe blood pressure (160 or higher systolic, or 110 or higher diastolic)",
        "r_bp_lo": "Very low systolic blood pressure (under 90)",
        "r_hr": "Very fast heart rate (over 120)",
        "r_fever": "Fever (38.0 °C or higher)",
        "r_ai": "AI score",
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
        "r_bp_hi": "Umfutho wegazi ophezulu kakhulu (u-160 noma ngaphezulu, noma u-110 noma ngaphezulu ophansi)",
        "r_bp_lo": "Umfutho wegazi ophansi kakhulu (ngaphansi kuka-90)",
        "r_hr": "Inhliziyo ishaya ngokushesha kakhulu (ngaphezu kuka-120)",
        "r_fever": "Imfiva (38.0 °C noma ngaphezulu)",
        "r_ai": "Amaphuzu e-AI",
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
        "r_bp_hi": "Ernstige bloeddruk (160 of hoër sistolies, of 110 of hoër diastolies)",
        "r_bp_lo": "Baie lae sistoliese bloeddruk (onder 90)",
        "r_hr": "Baie vinnige hartklop (bo 120)",
        "r_fever": "Koors (38,0 °C of hoër)",
        "r_ai": "KI-telling",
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


