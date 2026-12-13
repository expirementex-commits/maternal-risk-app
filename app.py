import streamlit as st
import joblib, pandas as pd

st.set_page_config(page_title="Maternal Risk Screening Aid", page_icon="🤰")
model = joblib.load("model (1).joblib")

st.title("Maternal Risk Screening Aid")
st.warning("Screening aid only. It does not diagnose and does not "
           "replace a nurse's or doctor's judgement.")

if "queue" not in st.session_state:
    st.session_state.queue = []

def level(p):
    if p >= 0.4: return "🔴 URGENT"
    if p >= 0.2: return "🟡 WATCH"
    return "🟢 Lower concern"

st.subheader("Add a patient")
pid = st.text_input("Patient number (no names)", "P1")
age = st.number_input("Age (years)", 10, 60, 25)
sys_bp = st.number_input("Systolic BP (mmHg)", 60, 200, 120)
dia = st.number_input("Diastolic BP (mmHg)", 40, 140, 80)
bs = st.number_input("Blood sugar (mmol/L)", 3.0, 25.0, 7.0)
temp = st.number_input("Temperature (°C)", 34.0, 42.0, 36.8)
hr = st.number_input("Heart rate (bpm)", 40, 160, 80)

if st.button("Add to queue"):
    temp_f = temp * 9/5 + 32
    row = pd.DataFrame([[age, sys_bp, dia, bs, temp_f, hr]],
        columns=["Age","SystolicBP","DiastolicBP","BS","BodyTemp","HeartRate"])
    p = float(model.predict_proba(row)[0][1])
    st.session_state.queue.append({
        "Patient": pid, "Risk": level(p),
        "High-risk chance (%)": round(p * 100),
        "BP": f"{sys_bp}/{dia}", "Sugar": bs,
        "Temp °C": temp, "Pulse": hr, "Age": age})

st.subheader("Waiting room: most urgent first")
if st.session_state.queue:
    q = pd.DataFrame(st.session_state.queue)
    q = q.sort_values("High-risk chance (%)", ascending=False)
    st.dataframe(q, hide_index=True)
    if st.button("Clear queue"):
        st.session_state.queue = []
        st.rerun()
else:
    st.info("No patients yet. Add one above.")

with st.expander("How it works"):
    st.write("A Random Forest model learned from 452 unique patient "
             "records (Maternal Health Risk dataset). It looks at age, "
             "blood pressure, blood sugar, temperature and heart rate.")
    st.write("Tested on every record: it catches about 84% of "
             "high-risk mothers when the yellow and red levels are "
             "counted, so about 1 in 6 can still be missed. "
             "Green means lower concern, never safe.")
