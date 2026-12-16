from datetime import datetime
import json
import uuid
from pathlib import Path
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

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "model (1).joblib"
QUEUE_FILE = BASE_DIR / "offline_queue.json"
STATS_FILE = BASE_DIR / "shift_stats.json"

PRESETS = {
    "routine": {
        "pid": "P-ROUTINE",
        "age": 25,
        "sys_bp": 110,
        "dia_bp": 70,
        "bs": 6.5,
        "temp": 36.8,
        "hr": 78,
    },
    "watch": {
        "pid": "P-WATCH",
        "age": 34,
        "sys_bp": 135,
        "dia_bp": 88,
        "bs": 9.2,
        "temp": 37.2,
        "hr": 96,
    },
    "urgent": {
        "pid": "P-URGENT",
        "age": 38,
        "sys_bp": 165,
        "dia_bp": 112,
        "bs": 12.0,
        "temp": 38.2,
        "hr": 125,
    },
}


@st.cache_resource
def load_model():
    return joblib.load(MODEL_PATH)


def load_json_file(path, default):
    if path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            return default
    return default


def save_json_file(path, payload):
    try:
        path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    except Exception:
        pass


model = load_model()

TEXT = {
    "English": {
        "title": "Maternal Risk Screening Aid",
        "disc": "Screening aid only. It does not diagnose and does not replace a nurse's or doctor's judgement.",
        "offline_badge": "Local storage active: waiting room and shift stats are saved on this device.",
        "presets": "Quick-fill sample patients",
        "p_routine": "Fill: Lower concern",
        "p_watch": "Fill: Watch",
        "p_urgent": "Fill: Urgent",
        "add": "Add a patient",
        "pid": "Patient number (no names)",
        "age": "Age (years)",
        "sys": "Systolic BP (mmHg)",
        "dia": "Diastolic BP (mmHg)",
        "bs": "Blood sugar (mmol/L)",
        "temp": "Temperature (°C)",
        "hr": "Heart rate (bpm)",
        "manual_override": "Manual priority override",
        "ov_none": "None (use AI + rules)",
        "ov_watch": "Escalate to at least WATCH",
        "ov_urgent": "Escalate to URGENT",
        "ov_reason": "Override note (optional, e.g. headache/blurred vision)",
        "btn": "Add to queue",
        "queue": "Waiting room: most urgent first",
        "empty": "No patients yet. Add one above.",
        "m_total": "Waiting",
        "m_urgent": "Urgent",
        "m_watch": "Watch",
        "search_lbl": "Search patient number or reason",
        "filter_lbl": "Filter by risk level",
        "f_all": "All levels",
        "f_urgent_only": "URGENT only",
        "f_watch_urgent": "WATCH & URGENT",
        "no_match": "No queued patients match the current search or filter.",
        "select_hint": "Click a row in the queue below to select a patient, then click 'Mark attended & remove'.",
        "no_selection": "Please select a patient row in the queue first.",
        "remove_attended": "Mark attended & remove",
        "clear": "Clear queue",
        "lvl": ["Lower concern", "WATCH", "URGENT"],
        "chance": "High-risk chance (%)",
        "c_pat": "Patient",
        "c_res": "Result",
        "c_wait": "Wait (min)",
        "c_age": "Age",
        "c_why": "Why",
        "e_order": "Systolic BP must be higher than diastolic BP. Please check the values.",
        "r_bp_hi": "Severe blood pressure (160 or higher systolic, or 110 or higher diastolic)",
        "r_bp_lo": "Very low systolic blood pressure (under 90)",
        "r_hr": "Very fast heart rate (over 120)",
        "r_fever": "Fever (38.0 °C or higher)",
        "r_ai": "AI score",
        "r_manual": "Manual override",
        "lowcare": "Lower concern never means safe.",
        "shift_title": "Shift summary",
        "s_screened": "Screened",
        "s_attended": "Attended",
        "s_urgent_seen": "Urgent seen",
        "download_csv": "Download shift summary (CSV)",
        "reset_shift": "Reset shift summary",
    },
    "isiZulu": {
        "title": "Isisiza Sokuhlola Ingozi Yomama",
        "disc": "Isisiza sokuhlola kuphela. Asenzi ukuxilonga futhi asithathi indawo yokwahlulela komhlengikazi noma kadokotela.",
        "offline_badge": "Isitoreji sendawo siyasebenza: umugqa nezibalo zeshifu zigcinwa kule divayisi.",
        "presets": "Gcwalisa isiguli sesampula ngokushesha",
        "p_routine": "Gcwalisa: Ukukhathazeka okuncane",
        "p_watch": "Gcwalisa: Qaphela",
        "p_urgent": "Gcwalisa: Kuphuthuma",
        "add": "Faka isiguli",
        "pid": "Inombolo yesiguli (ngaphandle kwamagama)",
        "age": "Iminyaka (yobudala)",
        "sys": "Umfutho wegazi ophezulu (mmHg)",
        "dia": "Umfutho wegazi ophansi (mmHg)",
        "bs": "Ushukela egazini (mmol/L)",
        "temp": "Izinga lokushisa (°C)",
        "hr": "Ukushaya kwenhliziyo (ngomzuzu)",
        "manual_override": "Ukuphakamisa izinga ngesandla",
        "ov_none": "Akukho (sebenzisa i-AI nemithetho)",
        "ov_watch": "Khuphulela okungenani ku-QAPHELA",
        "ov_urgent": "Khuphulela ku-KUPHUTHUMA",
        "ov_reason": "Inothi lokuphakamisa (uma likhona, isb. ikhanda elibuhlungu)",
        "btn": "Faka emgqeni",
        "queue": "Igumbi lokulinda: abaphuthumayo kuqala",
        "empty": "Azikho iziguli okwamanje. Faka esisodwa ngenhla.",
        "m_total": "Abalindile",
        "m_urgent": "Abaphuthumayo",
        "m_watch": "Qaphela",
        "search_lbl": "Sesha inombolo yesiguli noma isizathu",
        "filter_lbl": "Hlunga ngezinga lengozi",
        "f_all": "Wonke amazinga",
        "f_urgent_only": "KUPHUTHUMA kuphela",
        "f_watch_urgent": "QAPHELA ne-KUPHUTHUMA",
        "no_match": "Azikho iziguli emgqeni ezihambisana nosesho noma ukuhlunga.",
        "select_hint": "Chofoza umugqa wesiguli ngezansi ukuze ukhethe, bese ucindezela 'Susa isiguli esesibhekiwe'.",
        "no_selection": "Sicela ukhethe umugqa wesiguli emgqeni kuqala.",
        "remove_attended": "Susa isiguli esesibhekiwe",
        "clear": "Sula umugqa",
        "lvl": ["Ukukhathazeka okuncane", "QAPHELA", "KUPHUTHUMA"],
        "chance": "Ithuba lengozi ephezulu (%)",
        "c_pat": "Isiguli",
        "c_res": "Umphumela",
        "c_wait": "Ukulinda (imiz)",
        "c_age": "Iminyaka",
        "c_why": "Isizathu",
        "e_order": "Umfutho wegazi ophezulu kumele ube ngaphezulu kophansi. Sicela uhlole amanani.",
        "r_bp_hi": "Umfutho wegazi ophezulu kakhulu (u-160 noma ngaphezulu, noma u-110 noma ngaphezulu ophansi)",
        "r_bp_lo": "Umfutho wegazi ophansi kakhulu (ngaphansi kuka-90)",
        "r_hr": "Inhliziyo ishaya ngokushesha kakhulu (ngaphezu kuka-120)",
        "r_fever": "Imfiva (38.0 °C noma ngaphezulu)",
        "r_ai": "Amaphuzu e-AI",
        "r_manual": "Ukuphakamisa ngesandla",
        "lowcare": "Ukukhathazeka okuncane akusho ukuphepha.",
        "shift_title": "Isifinyezo seshifu",
        "s_screened": "Abahloliwe",
        "s_attended": "Ababhekiwe",
        "s_urgent_seen": "Abaphuthumayo ababhekiwe",
        "download_csv": "Landa isifinyezo seshifu (CSV)",
        "reset_shift": "Setha kabusha isifinyezo",
    },
    "Afrikaans": {
        "title": "Hulpmiddel vir Moederrisiko-sifting",
        "disc": "Slegs 'n siftingshulpmiddel. Dit stel nie diagnoses nie en vervang nie 'n verpleegster of dokter se oordeel nie.",
        "offline_badge": "Plaaslike berging aktief: wagkamer en skofstatistiek word op hierdie toestel gestoor.",
        "presets": "Vul voorbeeldpasiënte vinnig in",
        "p_routine": "Vul: Laer kommer",
        "p_watch": "Vul: Oplet",
        "p_urgent": "Vul: Dringend",
        "add": "Voeg 'n pasiënt by",
        "pid": "Pasiëntnommer (geen name)",
        "age": "Ouderdom (jare)",
        "sys": "Sistoliese bloeddruk (mmHg)",
        "dia": "Diastoliese bloeddruk (mmHg)",
        "bs": "Bloedsuiker (mmol/L)",
        "temp": "Temperatuur (°C)",
        "hr": "Hartklop (slae per minuut)",
        "manual_override": "Handmatige prioriteit-oorheersing",
        "ov_none": "Geen (gebruik KI + reëls)",
        "ov_watch": "Verhoog tot ten minste OPLET",
        "ov_urgent": "Verhoog tot DRINGEND",
        "ov_reason": "Oorheersingsnota (opsioneel, bv. hoofpyn/waas sig)",
        "btn": "Voeg by tou",
        "queue": "Wagkamer: mees dringend eerste",
        "empty": "Nog geen pasiënte nie. Voeg een hierbo by.",
        "m_total": "Wag",
        "m_urgent": "Dringend",
        "m_watch": "Oplet",
        "search_lbl": "Soek pasiëntnommer of rede",
        "filter_lbl": "Filtreer volgens risikovlak",
        "f_all": "Alle vlakke",
        "f_urgent_only": "Slegs DRINGEND",
        "f_watch_urgent": "OPLET & DRINGEND",
        "no_match": "Geen pasiënte in die tou pas by die soektog of filter nie.",
        "select_hint": "Klik op 'n ry in die tou hieronder om 'n pasiënt te kies, en klik dan 'Merk as gehelp & verwyder'.",
        "no_selection": "Kies asseblief eers 'n pasiëntry in die tou.",
        "remove_attended": "Merk as gehelp & verwyder",
        "clear": "Maak tou leeg",
        "lvl": ["Laer kommer", "OPLET", "DRINGEND"],
        "chance": "Kans op hoë risiko (%)",
        "c_pat": "Pasiënt",
        "c_res": "Uitslag",
        "c_wait": "Wag (min)",
        "c_age": "Ouderdom",
        "c_why": "Rede",
        "e_order": "Sistoliese bloeddruk moet hoër wees as diastoliese bloeddruk. Kontroleer asseblief die waardes.",
        "r_bp_hi": "Ernstige bloeddruk (160 of hoër sistolies, of 110 of hoër diastolies)",
        "r_bp_lo": "Baie lae sistoliese bloeddruk (onder 90)",
        "r_hr": "Baie vinnige hartklop (bo 120)",
        "r_fever": "Koors (38,0 °C of hoër)",
        "r_ai": "KI-telling",
        "r_manual": "Handmatige oorheersing",
        "lowcare": "Laer kommer beteken nooit veilig nie.",
        "shift_title": "Skofopsomming",
        "s_screened": "Gekeur",
        "s_attended": "Gehelp",
        "s_urgent_seen": "Dringend gehelp",
        "download_csv": "Laai skofopsomming af (CSV)",
        "reset_shift": "Herstel skofopsomming",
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


def final_level(p, severe, flags, override_mode="none"):
    if p >= 0.4 or severe:
        lvl = 2
    elif p >= 0.2 or flags:
        lvl = 1
    else:
        lvl = 0

    if override_mode == "urgent":
        return max(lvl, 2)
    if override_mode == "watch":
        return max(lvl, 1)
    return lvl


def sort_queue(queue):
    return sorted(queue, key=lambda r: (r["lvl"], r["p"]), reverse=True)


def wait_minutes(record):
    added_str = record.get("added_at")
    if not added_str:
        return 0
    try:
        added_dt = datetime.fromisoformat(added_str)
        elapsed = (datetime.now() - added_dt).total_seconds() / 60.0
        return max(0, int(elapsed))
    except Exception:
        return 0


def build_why_text(record, T):
    why = [T[k] for k in record.get("flags", [])]
    if record.get("override_mode") and record["override_mode"] != "none":
        note = record.get("override_note", "").strip()
        label = f"{T['r_manual']} ({T['lvl'][record['lvl']]})"
        if note:
            label = f"{label}: {note}"
        why.append(label)
    if record["p"] >= 0.2:
        why.append(f"{T['r_ai']}: {round(record['p'] * 100)}%")
    return ", ".join(why)


lang = st.selectbox("Language / Ulimi / Taal", list(TEXT))
T = {**TEXT["English"], **TEXT[lang]}

st.title(T["title"])
st.warning(T["disc"])
st.caption(f"💾 {T['offline_badge']}")

if "queue" not in st.session_state:
    st.session_state.queue = load_json_file(QUEUE_FILE, [])
if "last_summary" not in st.session_state:
    st.session_state.last_summary = None
if "shift_stats" not in st.session_state:
    st.session_state.shift_stats = load_json_file(
        STATS_FILE,
        {"screened": 0, "attended": 0, "urgent_seen": 0, "logs": []},
    )
if "form_vals" not in st.session_state:
    st.session_state.form_vals = dict(PRESETS["routine"])

st.caption(T["presets"])
b1, b2, b3 = st.columns(3)
with b1:
    if st.button(T["p_routine"]):
        st.session_state.form_vals = dict(PRESETS["routine"])
        st.rerun()
with b2:
    if st.button(T["p_watch"]):
        st.session_state.form_vals = dict(PRESETS["watch"])
        st.rerun()
with b3:
    if st.button(T["p_urgent"]):
        st.session_state.form_vals = dict(PRESETS["urgent"])
        st.rerun()

fv = st.session_state.form_vals

st.subheader(T["add"])
with st.form("add_patient_form", clear_on_submit=False):
    pid = st.text_input(T["pid"], value=fv["pid"])
    age = st.number_input(T["age"], min_value=10, max_value=60, value=int(fv["age"]))
    sys_bp = st.number_input(T["sys"], min_value=60, max_value=200, value=int(fv["sys_bp"]))
    dia = st.number_input(T["dia"], min_value=40, max_value=140, value=int(fv["dia_bp"]))
    bs = st.number_input(T["bs"], min_value=3.0, max_value=25.0, value=float(fv["bs"]))
    temp = st.number_input(T["temp"], min_value=34.0, max_value=42.0, value=float(fv["temp"]))
    hr = st.number_input(T["hr"], min_value=40, max_value=160, value=int(fv["hr"]))

    override_choice = st.selectbox(
        T["manual_override"],
        options=["none", "watch", "urgent"],
        format_func=lambda mode: {
            "none": T["ov_none"],
            "watch": T["ov_watch"],
            "urgent": T["ov_urgent"],
        }[mode],
    )
    override_note = st.text_input(T["ov_reason"], value="")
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
        lvl = final_level(p, severe, flags, override_choice)
        clean_pid = pid.strip() or "Unnamed"
        now_iso = datetime.now().isoformat(timespec="seconds")

        record = {
            "uid": str(uuid.uuid4()),
            "pid": clean_pid,
            "p": p,
            "flags": flags,
            "override_mode": override_choice,
            "override_note": override_note.strip(),
            "lvl": lvl,
            "bp": f"{sys_bp}/{dia}",
            "bs": bs,
            "temp": temp,
            "hr": hr,
            "age": age,
            "added_at": now_iso,
        }
        st.session_state.queue.append(record)
        save_json_file(QUEUE_FILE, st.session_state.queue)

        st.session_state.shift_stats["screened"] += 1
        st.session_state.shift_stats["logs"].append(
            {
                "added_at": now_iso,
                "pid": clean_pid,
                "level": T["lvl"][lvl],
                "chance_pct": round(p * 100),
                "bp": f"{sys_bp}/{dia}",
                "bs": bs,
                "temp_c": temp,
                "hr": hr,
                "age": age,
                "status": "Queued",
                "wait_min": 0,
                "why": build_why_text(record, T),
            }
        )
        save_json_file(STATS_FILE, st.session_state.shift_stats)

        st.session_state.last_summary = (
            f"{clean_pid} | {sys_bp}/{dia} mmHg | {bs} mmol/L | {temp} °C | {hr} bpm | {age}"
        )
    else:
        st.error(T["e_order"])

if st.session_state.last_summary:
    st.caption(st.session_state.last_summary)

st.subheader(T["queue"])
if st.session_state.queue:
    q_all = sort_queue(st.session_state.queue)

    m1, m2, m3 = st.columns(3)
    m1.metric(T["m_total"], len(q_all))
    m2.metric(T["m_urgent"], sum(1 for r in q_all if r["lvl"] == 2))
    m3.metric(T["m_watch"], sum(1 for r in q_all if r["lvl"] == 1))

    f_col1, f_col2 = st.columns(2)
    with f_col1:
        search_q = st.text_input(T["search_lbl"], value="").strip().lower()
    with f_col2:
        filter_mode = st.selectbox(
            T["filter_lbl"],
            options=["all", "urgent_only", "watch_urgent"],
            format_func=lambda m: {
                "all": T["f_all"],
                "urgent_only": T["f_urgent_only"],
                "watch_urgent": T["f_watch_urgent"],
            }[m],
        )

    q = []
    for r in q_all:
        if filter_mode == "urgent_only" and r["lvl"] != 2:
            continue
        if filter_mode == "watch_urgent" and r["lvl"] < 1:
            continue
        why_str = build_why_text(r, T)
        haystack = f"{r['pid']} {T['lvl'][r['lvl']]} {why_str}".lower()
        if search_q and search_q not in haystack:
            continue
        q.append(r)

    if q:
        st.caption(T["select_hint"])

        rows = []
        for r in q:
            rows.append(
                {
                    T["c_pat"]: r["pid"],
                    T["c_res"]: f"{DOTS[r['lvl']]} {T['lvl'][r['lvl']]}",
                    T["chance"]: round(r["p"] * 100),
                    T["c_wait"]: wait_minutes(r),
                    "BP": r["bp"],
                    "BS": r["bs"],
                    "°C": r["temp"],
                    "bpm": r["hr"],
                    T["c_age"]: r["age"],
                    T["c_why"]: build_why_text(r, T),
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
                    target = q[selected_rows[0]]
                    waited = wait_minutes(target)
                    st.session_state.queue = [
                        r for r in st.session_state.queue if r["uid"] != target["uid"]
                    ]
                    save_json_file(QUEUE_FILE, st.session_state.queue)

                    st.session_state.shift_stats["attended"] += 1
                    if target["lvl"] == 2:
                        st.session_state.shift_stats["urgent_seen"] += 1
                    st.session_state.shift_stats["logs"].append(
                        {
                            "added_at": datetime.now().isoformat(timespec="seconds"),
                            "pid": target["pid"],
                            "level": T["lvl"][target["lvl"]],
                        "chance_pct": round(target["p"] * 100),
                            "bp": target["bp"],
                            "bs": target["bs"],
                            "temp_c": target["temp"],
                            "hr": target["hr"],
                            "age": target["age"],
                            "status": "Attended",
                            "wait_min": waited,
                            "why": build_why_text(target, T),
                        }
                    )
                    save_json_file(STATS_FILE, st.session_state.shift_stats)
                    st.rerun()
                else:
                    st.warning(T["no_selection"])
        with col_clr:
            if st.button(T["clear"]):
                st.session_state.queue = []
                save_json_file(QUEUE_FILE, st.session_state.queue)
                st.rerun()
    else:
        st.info(T["no_match"])

    st.caption(T["lowcare"])
else:
    st.info(T["empty"])

st.divider()
st.subheader(T["shift_title"])
stats = st.session_state.shift_stats
s1, s2, s3 = st.columns(3)
s1.metric(T["s_screened"], stats["screened"])
s2.metric(T["s_attended"], stats["attended"])
s3.metric(T["s_urgent_seen"], stats["urgent_seen"])

log_df = pd.DataFrame(stats.get("logs", []))
sc1, sc2 = st.columns(2)
with sc1:
    st.download_button(
        label=T["download_csv"],
        data=log_df.to_csv(index=False).encode("utf-8"),
        file_name=f"shift_summary_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
        mime="text/csv",
    )
with sc2:
    if st.button(T["reset_shift"]):
        st.session_state.shift_stats = {
            "screened": 0,
            "attended": 0,
            "urgent_seen": 0,
            "logs": [],
        }
        save_json_file(STATS_FILE, st.session_state.shift_stats)
        st.rerun()

with st.expander("How it works (English)"):
    st.write(
        "A Random Forest model learned from 452 unique patient records. Danger-sign rules "
        "(severe blood pressure, very fast pulse, very low blood pressure, fever) raise the "
        "level whatever the AI score is. Screening aid only."
    )

