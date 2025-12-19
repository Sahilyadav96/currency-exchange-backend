from flask import Flask, jsonify
from flask_cors import CORS
import requests

app = Flask(__name__)
CORS(app)

@app.route("/")
def home():
    return "Currency Tracker Backend Running"

# ---------- FOREX (OPTIONAL DISPLAY) ----------
@app.route("/api/forex/<base>")
def forex(base):
    url = f"https://api.exchangerate-api.com/v4/latest/{base}"
    return jsonify(requests.get(url).json())

# ---------- CRYPTO LIVE ----------
@app.route("/api/crypto/live")
def crypto_live():
    url = (
        "https://api.coingecko.com/api/v3/simple/price"
        "?ids=bitcoin,ethereum"
        "&vs_currencies=usd,inr"
        "&include_24hr_high=true"
        "&include_24hr_low=true"
    )

    res = requests.get(url, timeout=10)
    return jsonify(res.json() if res.status_code == 200 else {})

# ---------- CRYPTO HISTORY ----------
@app.route("/api/crypto/history/<coin>/<days>")
def crypto_history(coin, days):
    try:
        url = (
            f"https://api.coingecko.com/api/v3/coins/{coin}/market_chart"
            f"?vs_currency=usd&days={days}"
        )

        res = requests.get(url, timeout=10)

        if res.status_code != 200:
            return jsonify({"prices": []})

        data = res.json()

        if "prices" not in data:
            return jsonify({"prices": []})

        return jsonify(data)

    except Exception as e:
        print("History error:", e)
        return jsonify({"prices": []})

# ---------- STABLE CURRENCY CONVERSION ----------
@app.route("/api/convert/<base>/<target>/<amount>")
def convert(base, target, amount):
    try:
        url = f"https://api.exchangerate-api.com/v4/latest/{base}"
        res = requests.get(url, timeout=10)

        if res.status_code != 200:
            return jsonify({"error": "Conversion unavailable"}), 503

        data = res.json()

        if "rates" not in data or target not in data["rates"]:
            return jsonify({"error": "Rate unavailable"}), 503

        rate = data["rates"][target]
        amount = float(amount)

        return jsonify({
            "base": base,
            "target": target,
            "amount": amount,
            "converted": amount * rate,
            "rate": rate
        })

    except Exception as e:
        print("Convert error:", e)
        return jsonify({"error": "Conversion failed"}), 500

# ---------- COIN LIST FOR DASHBOARD ----------
@app.route("/api/coins")
def coin_list():
    try:
        url = (
            "https://api.coingecko.com/api/v3/coins/markets"
            "?vs_currency=usd"
            "&order=market_cap_desc"
            "&per_page=50"
            "&page=1"
            "&sparkline=false"
        )

        res = requests.get(url, timeout=10)

        if res.status_code != 200:
            return jsonify([])

        return jsonify(res.json())

    except Exception as e:
        print("Coins error:", e)
        return jsonify([])


# ---------- START SERVER ----------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
