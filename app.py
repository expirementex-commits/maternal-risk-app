import streamlit as st
import joblib, pandas as pd

model = joblib.load("model (1).joblib")

st.title("Maternal Risk Screening Aid")
st.caption("Supports nurses. Does not replace clinical judgement.")

age  = st.number_input("Age (years)", 10, 60, 25)
sys  = st.number_input("Systolic BP (mmHg)", 60, 200, 120)
dia  = st.number_input("Diastolic BP (mmHg)", 40, 140, 80)
bs   = st.number_input("Blood sugar (mmol/L)", 3.0, 25.0, 7.0)
temp = st.number_input("Temperature (°C)", 34.0, 42.0, 36.8)
hr   = st.number_input("Heart rate (bpm)", 40, 160, 80)

if st.button("Check risk"):
    temp_f = temp * 9/5 + 32   # dataset uses °F
    row = pd.DataFrame([[age, sys, dia, bs, temp_f, hr]],
        columns=["Age","SystolicBP","DiastolicBP","BS","BodyTemp","HeartRate"])
    p = model.predict_proba(row)[0][1]

    if p >= 0.4:
        st.error(f"🔴 URGENT: high-risk probability {p:.0%}")
    elif p >= 0.2:
        st.warning(f"🟡 WATCH: probability {p:.0%}")
    else:
        st.success(f"🟢 Lower concern: probability {p:.0%}")
