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
    return jsonify(requests.get(url).json())

# ---------- CRYPTO HISTORY ----------
@app.route("/api/crypto/history/<coin>/<days>")
def crypto_history(coin, days):
    url = (
        f"https://api.coingecko.com/api/v3/coins/{coin}/market_chart"
        f"?vs_currency=usd&days={days}"
    )
    return jsonify(requests.get(url).json())

# ---------- STABLE CURRENCY CONVERSION ----------
@app.route("/api/convert/<base>/<target>/<amount>")
def convert(base, target, amount):
    base = base.upper()
    target = target.upper()
    amount = float(amount)

    # CoinGecko provides reliable forex via USD base
    url = "https://api.coingecko.com/api/v3/simple/price"
    params = {
        "ids": "usd",
        "vs_currencies": "usd,inr,eur"
    }

    data = requests.get(url, params=params).json()
    usd_rates = data["usd"]

    rates = {
        "USD": 1,
        "INR": usd_rates["inr"],
        "EUR": usd_rates["eur"]
    }

    if base not in rates or target not in rates:
        return jsonify({"error": "Unsupported currency"}), 400

    converted = amount * (rates[target] / rates[base])

    return jsonify({
        "base": base,
        "target": target,
        "amount": amount,
        "converted": round(converted, 2)
    })
# ---------- COIN LIST FOR DASHBOARD ----------
@app.route("/api/coins")
def coin_list():
    url = (
        "https://api.coingecko.com/api/v3/coins/markets"
        "?vs_currency=usd"
        "&order=market_cap_desc"
        "&per_page=50"
        "&page=1"
        "&sparkline=false"
    )
    return jsonify(requests.get(url).json())


# ---------- START SERVER ----------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
