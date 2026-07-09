import whisper

print("Loading model...")

model = whisper.load_model("base")

print("Transcribing audio...")

result = model.transcribe("audio/New Project.mp3")

print("\n===== TRANSCRIBED TEXT =====\n")
print(result["text"])