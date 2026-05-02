import streamlit as st
from streamlit_autorefresh import st_autorefresh
import datetime
import numpy as np
import folium
from streamlit_folium import st_folium
from streamlit_geolocation import streamlit_geolocation
from geopy.geocoders import Nominatim
import webbrowser
import urllib.parse
import uuid
import requests
import concurrent.futures
import speech_recognition as sr

# ---------------------------
# CONFIG
# ---------------------------
BACKEND_URL = "http://10.245.59.45:5000"
st.set_page_config(page_title="Women Safety AI", layout="wide")

# ---------------------------
# USER ID
# ---------------------------
if "user_id" not in st.session_state:
    st.session_state.user_id = str(uuid.uuid4())
user_id = st.session_state.user_id

st.title("🛡️ Women Safety AI System")

# ---------------------------
# INTERNET CHECK
# ---------------------------
test_offline = st.toggle("🔌 Simulate Offline Mode")

def is_online():
    if test_offline:
        return False
    try:
        requests.get("https://google.com", timeout=2)
        return True
    except:
        return False

# ---------------------------
# LOCATION
# ---------------------------
st.subheader("📍 Automatic Live Location")
location = streamlit_geolocation()

if not location or location["latitude"] is None:
    st.warning("⚠️ Please allow location access")
    st.stop()

lat = float(location["latitude"])
lon = float(location["longitude"])
st.success(f"{lat}, {lon}")

# ---------------------------
# CONTACTS
# ---------------------------
contacts = ["+919148955976"]

# ---------------------------
# SOS FUNCTION
# ---------------------------
def trigger_sos(reason="Manual"):
    maps_link = f"https://www.google.com/maps?q={lat},{lon}"
    message = f"""🚨 EMERGENCY ({reason})!
I need help.

📍 Location:
{maps_link}
"""
    encoded = urllib.parse.quote(message)

    if is_online():
        webbrowser.open(f"https://wa.me/{contacts[0].replace('+','')}?text={encoded}")
    else:
        webbrowser.open(f"sms:{contacts[0]}?body={encoded}")

# ---------------------------
# 🚨 SOS BUTTON
# ---------------------------
st.subheader("🚨 Emergency SOS")

if st.button("SEND SOS 🚨"):
    trigger_sos("Manual")
    st.success("⚡ SOS Triggered - SMS mode")

# ---------------------------
# RISK ENGINE
# ---------------------------
unsafe_zones = [
    (12.9716, 77.5946),
    (12.9352, 77.6245),
    (12.9081, 77.6476)
]

hour = datetime.datetime.now().hour
time_risk = 30 if (hour >= 20 or hour <= 5) else 10

area_risk = 0
for z in unsafe_zones:
    if np.sqrt((lat - z[0])**2 + (lon - z[1])**2) < 0.05:
        area_risk = 40

risk_score = time_risk + area_risk + np.random.randint(5, 20)

st.subheader("⚠️ Risk Level")

if risk_score > 60:
    st.error(f"🔴 High Risk ({risk_score})")
elif risk_score > 30:
    st.warning(f"🟠 Medium Risk ({risk_score})")
else:
    st.success(f"🟢 Low Risk ({risk_score})")

# ---------------------------
# 🔋 LOW BATTERY ALERT
# ---------------------------
st.subheader("🔋 Low Battery Emergency System")

battery = st.slider("Battery Level (%)", 0, 100, 50)

if "active_alert" not in st.session_state:
    st.session_state.active_alert = None

if battery < 10 and st.session_state.active_alert is None:
    st.session_state.active_alert = True
    trigger_sos("Low Battery")

if st.session_state.active_alert:
    st.error("⚠️ Low Battery Alert Triggered")

    col1, col2 = st.columns(2)

    with col1:
        if st.button("📡 Simulate Send Alert"):
            trigger_sos("Manual Battery Alert")

    with col2:
        if st.button("❌ Cancel Alert"):
            st.session_state.active_alert = None

# ---------------------------
# 🧭 ROUTE FEATURE
# ---------------------------
st.subheader("🧭 Find Safest Route")

destination = st.text_input("Enter Destination")

def geocode(dest):
    geo = Nominatim(user_agent="app")
    return geo.geocode(dest, timeout=3)

if destination and is_online():
    try:
        with concurrent.futures.ThreadPoolExecutor() as executor:
            d = executor.submit(geocode, destination).result(timeout=4)

        if d:
            m2 = folium.Map(location=[lat, lon], zoom_start=13)

            folium.Marker([lat, lon]).add_to(m2)
            folium.Marker([d.latitude, d.longitude]).add_to(m2)

            folium.PolyLine([[lat, lon], [d.latitude, d.longitude]], color="red").add_to(m2)
            folium.PolyLine([
                [lat, lon],
                [(lat+d.latitude)/2+0.02, (lon+d.longitude)/2-0.02],
                [d.latitude, d.longitude]
            ], color="green").add_to(m2)

            st_folium(m2, width=700, height=400, key="route_map")

    except:
        st.error("Routing failed")

# ---------------------------
# 🗺️ LIVE MAP (UPDATING)
# ---------------------------
st.subheader("🗺️ Live Map")

m = folium.Map(location=[lat, lon], zoom_start=15)

folium.Marker([lat, lon]).add_to(m)

for z in unsafe_zones:
    folium.Circle(location=z, radius=400, color="red", fill=True, fill_opacity=0.2).add_to(m)

st_folium(m, width=700, height=500, key=f"live_map_{lat}_{lon}")


# ---------------------------
# AUTO REFRESH
# ---------------------------
if is_online():
    st_autorefresh(interval=5000, key="refresh")
else:
    st.info("🛑 Offline mode → updates paused")