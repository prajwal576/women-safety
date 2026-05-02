from flask import Flask, request, jsonify
import datetime

app = Flask(__name__)

# store current + history
live_data = {}
history_data = {}

@app.route("/update_location", methods=["POST"])
def update_location():
    data = request.json
    user_id = data["user_id"]
    lat = data["lat"]
    lon = data["lon"]

    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # latest location
    live_data[user_id] = {
        "lat": lat,
        "lon": lon,
        "time": timestamp
    }

    # history path
    if user_id not in history_data:
        history_data[user_id] = []

    history_data[user_id].append({
        "lat": lat,
        "lon": lon,
        "time": timestamp
    })

    return jsonify({"status": "updated"})


@app.route("/get_last_seen/<user_id>")
def get_last_seen(user_id):
    if user_id in live_data:
        return jsonify(live_data[user_id])
    return {"error": "No data"}, 404


@app.route("/get_history/<user_id>")
def get_history(user_id):
    return jsonify(history_data.get(user_id, []))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)