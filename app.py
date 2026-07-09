import streamlit as st
import whisper
import re
import os

os.environ["PATH"] = "/opt/homebrew/bin:" + os.environ.get("PATH", "")
from datetime import datetime
from gtts import gTTS
from deep_translator import GoogleTranslator
from reportlab.pdfgen import canvas

# Live Recording
from streamlit_mic_recorder import mic_recorder


st.set_page_config(
    page_title="Medical Audio Assistant",
    layout="wide"
)

st.title("AI-Based Doctor-Patient Audio Extraction System")

st.write(
    "Upload doctor-patient audio or record live consultation and extract medical details automatically."
)
def extract_details(text):

    details = {}

    text_lower = text.lower()

    # ======================================
    # PATIENT NAME
    # ======================================

    details["Patient Name"] = "Not Found"

    name_patterns = [

        r"my name is\s+([A-Za-z]+(?:\s+[A-Za-z]+)?)",

        r"i am\s+([A-Za-z]+(?:\s+[A-Za-z]+)?)",

        r"this is\s+([A-Za-z]+(?:\s+[A-Za-z]+)?)",

        r"patient name\s*[:\-]?\s*([A-Za-z ]+)",

        r"name is\s+([A-Za-z]+(?:\s+[A-Za-z]+)?)"

    ]

    for pattern in name_patterns:

        match = re.search(
            pattern,
            text,
            re.IGNORECASE
        )

        if match:

            details["Patient Name"] = (
                match.group(1).strip()
            )

            break

    # ======================================
    # SYMPTOMS
    # ======================================

    symptoms_master = [

        "fever",
        "headache",
        "body pain",
        "sore throat",
        "dry cough",
        "cough",
        "cold",
        "vomiting",
        "nausea",
        "fatigue",
        "tired",
        "weakness",
        "eye pain",
        "redness",
        "loss of vision",
        "flashing lights",
        "shadowy shapes",
        "chest pain",
        "stomach pain",
        "breathing difficulty"

    ]

    found_symptoms = []

    for symptom in symptoms_master:

        if symptom in text_lower:

            found_symptoms.append(
                symptom
            )

    details["Symptoms"] = (

        ", ".join(found_symptoms)

        if found_symptoms

        else "Not Found"

    )

    # ======================================
    # DURATION
    # ======================================

    details["Duration"] = "Not Found"

    duration_patterns = [

        r"since yesterday",

        r"since yesterday evening",

        r"since this morning",

        r"for the past \w+ days?",

        r"for \w+ days?",

        r"for \w+ weeks?",

        r"for \w+ months?"

    ]

    for pattern in duration_patterns:

        match = re.search(
            pattern,
            text_lower
        )

        if match:

            details["Duration"] = (
                match.group(0)
            )

            break

    # ======================================
    # AFFECTED AREA
    # ======================================

    details["Affected Area"] = "Not Found"

    if "throat" in text_lower:

        details["Affected Area"] = "Throat"

    elif "eye" in text_lower:

        details["Affected Area"] = "Eye"

    elif "chest" in text_lower:

        details["Affected Area"] = "Chest"

    elif "head" in text_lower:

        details["Affected Area"] = "Head"

    # ======================================
    # DIAGNOSIS
    # ======================================

    diagnosis = []

    if (
        "fever" in text_lower
        and "sore throat" in text_lower
        and "cough" in text_lower
    ):

        diagnosis.append(
            "Upper Respiratory Tract Infection"
        )

    if (
        "viral upper respiratory tract infection"
        in text_lower
    ):

        diagnosis.append(
            "Upper Respiratory Tract Infection"
        )

    if (
        "loss of vision" in text_lower
        and "flashing lights" in text_lower
    ):

        diagnosis.append(
            "Retinal Detachment"
        )

    if (
        "headache" in text_lower
        and "fever" in text_lower
    ):

        diagnosis.append(
            "Viral Fever"
        )

    details["Possible Diagnosis"] = (

        ", ".join(
            list(set(diagnosis))
        )

        if diagnosis

        else "Not Found"

    )

    # ======================================
    # MEDICINES + DOSAGE
    # ======================================

    medicine_dosage = []

    if "paracetamol" in text_lower:

        medicine_dosage.append(
            "Paracetamol - 650 mg, One tablet after food, Three times daily"
        )

    if "cetirizine" in text_lower:

        medicine_dosage.append(
            "Cetirizine - 10 mg, One tablet at night for 5 days"
        )

    if "cough syrup" in text_lower:

        medicine_dosage.append(
            "Cough Syrup - 10 ml, Three times daily after meals"
        )

    if "vitamin c" in text_lower:

        medicine_dosage.append(
            "Vitamin C - One tablet daily after breakfast for 1 week"
        )

    if "vitamin b complex" in text_lower:

        medicine_dosage.append(
            "Vitamin B Complex - One tablet daily"
        )

    if "lubricating eye drops" in text_lower:

        medicine_dosage.append(
            "Lubricating Eye Drops - One drop four times daily"
        )

    if "artificial tear gel" in text_lower:

        medicine_dosage.append(
            "Artificial Tear Gel - Apply before sleep"
        )

    details["Medicine"] = (

        "\n".join(
            medicine_dosage
        )

        if medicine_dosage

        else "No medicine prescribed"

    )

    details["Dosage"] = (
        "Included with medicine details"
    )

    # ======================================
    # ADVICE
    # ======================================

    advice_list = []

    if "warm water" in text_lower:

        advice_list.append(
            "Drink plenty of warm water"
        )

    if "rest" in text_lower:

        advice_list.append(
            "Take adequate rest"
        )

    if "avoid cold drinks" in text_lower:

        advice_list.append(
            "Avoid cold drinks"
        )

    if "follow the prescribed dosage" in text_lower:

        advice_list.append(
            "Follow prescribed dosage"
        )

    if "return for further evaluation" in text_lower:

        advice_list.append(
            "Return for further evaluation if symptoms worsen"
        )

    details["Advice"] = (

        ", ".join(
            advice_list
        )

        if advice_list

        else "Follow Doctor's Instructions"

    )
 
    return details


def generate_pdf(text):

    pdf_file = "medical_report.pdf"

    c = canvas.Canvas(pdf_file)

    c.setFont(
        "Helvetica-Bold",
        16
    )

    c.drawString(
        50,
        800,
        "Medical Consultation Report"
    )

    c.setFont(
        "Helvetica",
        11
    )

    y = 760

    for line in text.split("\n"):

        c.drawString(
            50,
            y,
            line[:90]
        )

        y -= 20

        if y < 50:

            c.showPage()

            c.setFont(
                "Helvetica",
                11
            )

            y = 800

    c.save()

    return pdf_file
# ==================================================
# LIVE DOCTOR RECORDING
# ==================================================

st.subheader("🎤 Live Doctor Recording")

audio_data = mic_recorder(
    start_prompt="🎤 Start Recording",
    stop_prompt="⏹ Stop Recording",
    key="doctor_recorder"
)

live_audio_path = None

if audio_data:

    os.makedirs("audio", exist_ok=True)

    live_audio_path = "audio/live_recording.wav"

    with open(live_audio_path, "wb") as f:
        f.write(audio_data["bytes"])

    st.success("Live recording saved successfully")

    st.audio(live_audio_path)

    if st.button("Convert Live Recording"):

        with st.spinner("Loading Whisper Model..."):
            model = whisper.load_model("base")

        with st.spinner("Transcribing Live Recording..."):
            result = model.transcribe(
                live_audio_path
            )

        live_text = result["text"]

        st.subheader(
            "Transcribed Text (Live Recording)"
        )

        st.write(live_text)

        details = extract_details(
            live_text
        )

        st.subheader(
            "Extracted Medical Details"
        )

        for key, value in details.items():

            st.write(
                f"**{key}:** {value}"
            )

        summary = f"""
Patient Name: {details['Patient Name']}

Problem/Symptoms: {details['Symptoms']}

Duration: {details['Duration']}

Affected Area: {details['Affected Area']}

Possible Diagnosis: {details['Possible Diagnosis']}

Medicine and Dosage:
{details['Medicine']}

Advice:
{details['Advice']}
"""

        st.session_state["summary"] = summary

        st.success(
            "Live Recording Processed Successfully"
        )
        # ==================================================
# AUDIO FILE UPLOAD
# ==================================================

st.subheader("📂 Upload Audio File")

uploaded_file = st.file_uploader(
    "Upload MP3/WAV Audio",
    type=["mp3", "wav"]
)

if uploaded_file is not None:

    os.makedirs("audio", exist_ok=True)

    audio_path = os.path.join(
        "audio",
        uploaded_file.name
    )

    with open(audio_path, "wb") as f:
        f.write(uploaded_file.read())

    st.success(
        "Audio uploaded successfully"
    )

    st.audio(audio_path)

    if st.button(
        "Convert Uploaded Audio"
    ):

        with st.spinner(
            "Loading Whisper Model..."
        ):
            model = whisper.load_model(
                "base"
            )

        with st.spinner(
            "Transcribing Uploaded Audio..."
        ):

            result = model.transcribe(
                audio_path
            )

        text = result["text"]

        st.subheader(
            "Transcribed Text"
        )

        st.write(text)

        details = extract_details(
            text
        )

        st.subheader(
            "Extracted Medical Details"
        )

        for key, value in details.items():

            st.write(
                f"**{key}:** {value}"
            )

        summary = f"""
Patient Name: {details['Patient Name']}

Problem/Symptoms: {details['Symptoms']}

Duration: {details['Duration']}

Affected Area: {details['Affected Area']}

Possible Diagnosis: {details['Possible Diagnosis']}

Medicine and Dosage:
{details['Medicine']}

Advice:
{details['Advice']}
"""

        st.session_state[
            "summary"
        ] = summary

        st.success(
            "Audio Processed Successfully"
        )
        # ==================================================
# MULTILINGUAL PATIENT INSTRUCTION
# ==================================================

if "summary" in st.session_state:

    st.subheader(
        "🌍 Multilingual Patient Instruction"
    )

    language = st.selectbox(
        "Select Language",
        [
            "English",
            "Kannada",
            "Hindi",
            "Tamil",
            "Telugu"
        ]
    )

    lang_code = {
        "English": "en",
        "Kannada": "kn",
        "Hindi": "hi",
        "Tamil": "ta",
        "Telugu": "te"
    }

    summary = st.session_state[
        "summary"
    ]

    if language == "English":

        translated_summary = summary

    else:

        translated_summary = (
            GoogleTranslator(
                source="auto",
                target=lang_code[
                    language
                ]
            ).translate(
                summary
            )
        )

    st.subheader(
        "Patient Instructions"
    )

    st.write(
        translated_summary
    )

    # ==================================
    # GENERATE PATIENT AUDIO
    # ==================================

    if st.button(
        "Generate Patient Audio"
    ):

        tts = gTTS(
            text=translated_summary,
            lang=lang_code[
                language
            ]
        )

        output_audio = (
            "patient_instruction.mp3"
        )

        tts.save(
            output_audio
        )

        st.audio(
            output_audio
        )

        st.success(
            "Patient audio generated successfully"
        )

    # ==================================
    # GENERATE PDF REPORT
    # ==================================

    if st.button(
        "Generate PDF Report"
    ):

        pdf_file = generate_pdf(
            translated_summary
        )

        with open(
            pdf_file,
            "rb"
        ) as f:

            st.download_button(
                label="Download Medical Report PDF",
                data=f,
                file_name="medical_report.pdf",
                mime="application/pdf"
            )

        st.success(
            "PDF generated successfully"
        )
        # ==================================================
# MEDICINE REMINDER SYSTEM
# ==================================================

st.subheader("⏰ Medicine Reminder System")

if "reminders" not in st.session_state:
    st.session_state.reminders = []

reminder_medicine = st.text_input(
    "Medicine Name for Reminder"
)

reminder_type = st.selectbox(
    "Reminder Type",
    [
        "Morning Dose",
        "Afternoon Dose",
        "Night Dose"
    ]
)

reminder_time = st.time_input(
    "Reminder Time"
)

if st.button("Add Reminder"):

    if reminder_medicine:

        st.session_state.reminders.append(
            {
                "Medicine": reminder_medicine,
                "Dose Type": reminder_type,
                "Reminder Time": str(
                    reminder_time
                )
            }
        )

        st.success(
            "Reminder Added Successfully"
        )

    else:

        st.warning(
            "Please Enter Medicine Name"
        )

# =====================================
# DISPLAY REMINDERS
# =====================================

if len(
    st.session_state.reminders
) > 0:

    st.subheader(
        "Scheduled Reminders"
    )

    st.table(
        st.session_state.reminders
    )
    # ==================================================
# MEDICINE ADHERENCE TRACKER
# ==================================================

st.subheader("💊 Medicine Adherence Tracker")

medicine_name = st.text_input(
    "Medicine Name"
)

dose_time = st.selectbox(
    "Dose Time",
    [
        "Morning",
        "Afternoon",
        "Night"
    ]
)

taken = st.radio(
    "Medicine Status",
    [
        "Taken",
        "Not Taken"
    ]
)

remarks = st.text_area(
    "Remarks",
    placeholder="Enter side effects or comments if any"
)

if st.button("Save Record"):

    current_time = datetime.now().strftime(
        "%d-%m-%Y %H:%M:%S"
    )

    if medicine_name:

        st.success(
            "Medicine Record Saved Successfully"
        )

        st.write(
            "### Patient Entry"
        )

        st.write(
            f"**Medicine:** {medicine_name}"
        )

        st.write(
            f"**Dose Time:** {dose_time}"
        )

        st.write(
            f"**Status:** {taken}"
        )

        st.write(
            f"**Remarks:** {remarks if remarks else 'No remarks'}"
        )

        st.write(
            f"**Recorded On:** {current_time}"
        )

    else:

        st.warning(
            "Please Enter Medicine Name"
        )