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
        select_pat="Select patient to mark as attended",
        remove_attended="Mark attended & remove",
        clear="Clear queue",
        lvl=["Lower concern", "WATCH", "URGENT"],
        chance="High-risk chance (%)",
        c_pat="Patient",
        c_res="Result",
        c_age="Age",
        c_why="Why",
        e_order="Systolic BP must be higher than diastolic BP. Please check the values.",
        r_bp_hi="Severe blood pressure (160 or higher systolic, or 110 or higher diastolic)",
        r_bp_lo="Very low systolic blood pressure (under 90)",
        r_hr="Very fast heart rate (over 120)",
        r_fever="Fever (38.0 °C or higher)",
        r_ai="AI score",
        lowcare="Lower concern never means safe.",
    ),
    "isiZulu": dict(
        title="Isisiza Sokuhlola Ingozi Yomama",
        disc="Isisiza sokuhlola kuphela. Asenzi ukuxilonga futhi asithathi indawo yokwahlulela komhlengikazi noma kadokotela.",
        add="Faka isiguli",
        pid="Inombolo yesiguli (ngaphandle kwamagama)",
        age="Iminyaka (yobudala)",
        sys="Umfutho wegazi ophezulu (mmHg)",
        dia="Umfutho wegazi ophansi (mmHg)",
        bs="Ushukela egazini (mmol/L)",
        temp="Izinga lokushisa (°C)",
        hr="Ukushaya kwenhliziyo (ngomzuzu)",
        btn="Faka emgqeni",
        queue="Igumbi lokulinda: abaphuthumayo kuqala",
        empty="Azikho iziguli okwamanje. Faka esisodwa ngenhla.",
        select_pat="Khetha isiguli eseselashwe / sabhekwa",
        remove_attended="Susa isiguli esesibhekiwe",
        clear="Sula umugqa",
        lvl=["Ukukhathazeka okuncane", "QAPHELA", "KUPHUTHUMA"],
        chance="Ithuba lengozi ephezulu (%)",
        c_pat="Isiguli",
        c_res="Umphumela",
        c_age="Iminyaka",
        c_why="Isizathu",
        e_order="Umfutho wegazi ophezulu kumele ube ngaphezulu kophansi. Sicela uhlole amanani.",
        r_bp_hi="Umfutho wegazi ophezulu kakhulu (u-160 noma ngaphezulu, noma u-110 noma ngaphezulu ophansi)",
        r_bp_lo="Umfutho wegazi ophansi kakhulu (ngaphansi kuka-90)",
        r_hr="Inhliziyo ishaya ngokushesha kakhulu (ngaphezu kuka-120)",
        r_fever="Imfiva (38.0 °C noma ngaphezulu)",
        r_ai="Amaphuzu e-AI",
        lowcare="Ukukhathazeka okuncane akusho ukuphepha.",
    ),
    "Afrikaans": dict(
        title="Hulpmiddel vir Moederrisiko-sifting",
        disc="Slegs 'n siftingshulpmiddel. Dit stel nie diagnoses nie en vervang nie 'n verpleegster of dokter se oordeel nie.",
        add="Voeg 'n pasiënt by",
        pid="Pasiëntnommer (geen name)",
        age="Ouderdom (jare)",
        sys="Sistoliese bloeddruk (mmHg)",
        dia="Diastoliese bloeddruk (mmHg)",
        bs="Bloedsuiker (mmol/L)",
        temp="Temperatuur (°C)",
        hr="Hartklop (slae per minuut)",
        btn="Voeg by tou",
        queue="Wagkamer: mees dringend eerste",
        empty="Nog geen pasiënte nie. Voeg een hierbo by.",
        select_pat="Kies pasiënt wat reeds gehelp is",
        remove_attended="Merk as gehelp & verwyder",
        clear="Maak tou leeg",
        lvl=["Laer kommer", "OPLET", "DRINGEND"],
        chance="Kans op hoë risiko (%)",
        c_pat="Pasiënt",
        c_res="Uitslag",
        c_age="Ouderdom",
        c_why="Rede",
        e_order="Sistoliese bloeddruk moet hoër wees as diastoliese bloeddruk. Kontroleer asseblief die waardes.",
        r_bp_hi="Ernstige bloeddruk (160 of hoër sistolies, of 110 of hoër diastolies)",
        r_bp_lo="Baie lae sistoliese bloeddruk (onder 90)",
        r_hr="Baie vinnige hartklop (bo 120)",
        r_fever="Koors (38,0 °C of hoër)",
        r_ai="KI-telling",
        lowcare="Laer kommer beteken nooit veilig nie.",
    ),
}

DOTS = ["🟢", "🟡", "🔴"]


def check_rules(sys_bp, dia, temp_c, hr):
    # Cut-offs from national maternity guidance: confirm on the SA Maternity Case Record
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
        return 2 # URGENT
    if p >= 0.2 or flags:
        return 1 # WATCH
    return 0 # lower concern


def sort_queue(queue):
    return sorted(queue, key=lambda r: (r["lvl"], r["p"]), reverse=True)


lang = st.selectbox("Language / Ulimi / Taal", list(TEXT))
T = {**TEXT["English"], **TEXT[lang]}

st.title(T["title"])
st.warning(T["disc"])

if "queue" not in st.session_state:
    st.session_state.queue = []

st.subheader(T["add"])
pid = st.text_input(T["pid"], "P1")
age = st.number_input(T["age"], 10, 60, 25)
sys_bp = st.number_input(T["sys"], 60, 200, 120)
dia = st.number_input(T["dia"], 40, 140, 80)
bs = st.number_input(T["bs"], 3.0, 25.0, 7.0)
temp = st.number_input(T["temp"], 34.0, 42.0, 36.8)
hr = st.number_input(T["hr"], 40, 160, 80)

if st.button(T["btn"]):
    if sys_bp > dia:
        temp_f = temp * 9 / 5 + 32
        row = pd.DataFrame(
            [[age, sys_bp, dia, bs, temp_f, hr]],
            columns=["Age", "SystolicBP", "DiastolicBP", "BS", "BodyTemp", "HeartRate"],
        )
        p = float(model.predict_proba(row)[0][1])
        severe, flags = check_rules(sys_bp, dia, temp, hr)
        st.session_state.queue.append(
            {
                "uid": str(uuid.uuid4()),
                "pid": pid.strip() or "Unnamed",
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
        st.caption(f"{pid} | {sys_bp}/{dia} mmHg | {bs} mmol/L | {temp} °C | {hr} bpm | {age}")
    else:
        st.error(T["e_order"])

# TODO: Add future customisations here (e.g., extra clinical inputs, model comparison, or export/audit log)

st.subheader(T["queue"])
if st.session_state.queue:
    q = sort_queue(st.session_state.queue)

    # Remove an individual patient once attended
    options = {r["uid"]: f"{DOTS[r['lvl']]} {r['pid']} ({round(r['p'] * 100)}%)" for r in q}
    selected_uid = st.selectbox(
        T["select_pat"],
        options=list(options.keys()),
        format_func=lambda uid: options[uid],
    )

    col_att, col_clr = st.columns(2)
    with col_att:
        if st.button(T["remove_attended"]):
            st.session_state.queue = [r for r in st.session_state.queue if r["uid"] != selected_uid]
            st.rerun()
    with col_clr:
        if st.button(T["clear"]):
            st.session_state.queue = []
            st.rerun()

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

    st.dataframe(pd.DataFrame(rows), hide_index=True)
    st.caption(T["lowcare"])
else:
    st.info(T["empty"])

with st.expander("How it works (English)"):
    st.write(
        "A Random Forest model learned from 452 unique patient records. Danger-sign rules "
        "(severe blood pressure, very fast pulse, very low blood pressure, fever) raise the "
        "level whatever the AI score is. Screening aid only."
    )
