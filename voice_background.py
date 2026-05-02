import queue
import sounddevice as sd
import vosk
import json
import requests

# ---------------------------
# CONFIG
# ---------------------------
MODEL_PATH = "model"
BACKEND_URL = "http://127.0.0.1:5000/update_location"
USER_ID = "user_1"

LAT = 12.9716
LON = 77.5946

q = queue.Queue()

# ---------------------------
# AUDIO CALLBACK
# ---------------------------
def callback(indata, frames, time, status):
    if status:
        print(status)
    q.put(bytes(indata))

# ---------------------------
# LOAD MODEL
# ---------------------------
model = vosk.Model(MODEL_PATH)
recognizer = vosk.KaldiRecognizer(model, 16000)

print("🎤 Background voice assistant running...")
print("Say 'help' to trigger SOS")

# ---------------------------
# SEND SOS
# ---------------------------
def send_sos():
    try:
        data = {
            "user_id": USER_ID,
            "lat": LAT,
            "lon": LON
        }
        requests.post(BACKEND_URL, json=data)
        print("🚨 SOS SENT")
    except Exception as e:
        print("Error:", e)

# ---------------------------
# START LISTENING
# ---------------------------
with sd.RawInputStream(samplerate=16000, blocksize=8000, dtype='int16',
                       channels=1, callback=callback):

    while True:
        data = q.get()

        if recognizer.AcceptWaveform(data):
            result = json.loads(recognizer.Result())
            text = result.get("text", "")

            if text:
                print("Heard:", text)

            if "help" in text:
                print("🚨 HELP DETECTED!")
                send_sos()