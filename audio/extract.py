import whisper
import re

model = whisper.load_model("base")

result = model.transcribe("audio/New Project.mp3")

text = result["text"]

print("\n===== TRANSCRIBED TEXT =====\n")
print(text)

# Extract Patient Name
name_match = re.search(r"it's ([A-Za-z ]+) and", text, re.IGNORECASE)

if name_match:
    patient_name = name_match.group(1)
else:
    patient_name = "Not Found"

# Symptoms
symptoms = []

keywords = [
    "loss of vision",
    "flashing lights",
    "shadowy shapes",
    "blurry vision"
]

for k in keywords:
    if k.lower() in text.lower():
        symptoms.append(k)

print("\n===== EXTRACTED DETAILS =====")

print("Patient Name:", patient_name)

print("Symptoms:")
for s in symptoms:
    print("-", s)

# Duration
if "this morning" in text.lower():
    print("Duration: Since this morning")

# Eye affected
if "right eye" in text.lower():
    print("Affected Eye: Right Eye")

# Possible Diagnosis
diagnosis = []

possible = [
    "retinal detachment",
    "vitreous hemorrhage",
    "retinal vein occlusion",
    "retinal artery occlusion"
]

for d in possible:
    if d.lower() in text.lower():
        diagnosis.append(d)

print("\nPossible Diagnoses:")

for d in diagnosis:
    print("-", d)