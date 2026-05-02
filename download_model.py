import urllib.request
import zipfile
import os

url = "https://alphacephei.com/vosk/models/vosk-model-small-en-us-0.15.zip"
zip_file = "model.zip"

print("⬇️ Downloading model...")
urllib.request.urlretrieve(url, zip_file)

print("📦 Extracting...")
with zipfile.ZipFile(zip_file, 'r') as zip_ref:
    zip_ref.extractall()

# rename folder
import shutil
shutil.move("vosk-model-small-en-us-0.15", "model")

# delete zip
os.remove(zip_file)

print("✅ Model ready in 'model/' folder")