mport uuid
import joblib
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Maternal Risk Screening Aid", page_icon="🩺")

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
