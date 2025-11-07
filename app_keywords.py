# app_keywords.py - Flask API where keywords can force a specific flavor
from flask import Flask, request, jsonify
from flask_cors import CORS
import re
from datetime import datetime
import hashlib, random

app = Flask(__name__)
CORS(app)

FLAVORS = [
    "Vanilla","Chocolate","Strawberry","Mango","Pistachio",
    "Lemon","Coffee","Butterscotch","Blueberry","Mint","Cookies & Cream"
]

def norm(s: str) -> str:
    return re.sub(r"[^a-z0-9& ]+", " ", s.lower()).strip()

def flavor_from_keywords(text: str):
    t = norm(text)
    checks = [
        ("Cookies & Cream", ["cookies & cream","cookies and cream","cookies","oreo"]),
        ("Butterscotch", ["butterscotch"]),
        ("Blueberry", ["blueberry"]),
        ("Vanilla", ["vanilla"]),
        ("Chocolate", ["chocolate"]),
        ("Strawberry", ["strawberry"]),
        ("Mango", ["mango"]),
        ("Pistachio", ["pistachio"]),
        ("Lemon", ["lemon"]),
        ("Coffee", ["coffee"]),
        ("Mint", ["mint"]),
    ]
    for flavor, keys in checks:
        for k in keys:
            if k in t.split() or k in t:
                return flavor
    return None

def predict_flavor(month: str, location: str, temperature: float, keywords: str) -> str:
    chosen = flavor_from_keywords(keywords or "")
    if chosen:
        return chosen
    m = (month or "").lower()
    if m in ["march", "april", "may"]:
        return "Mango"
    if m in ["june", "july", "august"]:
        return "Lemon"
    if m in ["september", "october", "november"]:
        return "Chocolate"
    if m in ["december", "january", "february"]:
        return "Chocolate"
    if temperature <= 18:
        return "Chocolate"
    if temperature >= 30:
        return "Lemon"
    return "Vanilla"

def simulate_sales(day: str):
    seed = int(hashlib.md5(day.encode()).hexdigest(), 16) % (2**32 - 1)
    random.seed(seed)
    dt_obj = datetime.strptime(day, "%Y-%m-%d")
    month = dt_obj.month
    sales = []
    for f in FLAVORS:
        base = random.randint(40, 120)
        if f == "Mango" and month in [4,5,6,7]:
            base += random.randint(60, 160)
        if f in ["Chocolate","Coffee"] and month in [11,12,1,2]:
            base += random.randint(40, 120)
        if f == "Lemon" and month in [4,5,6,7,8]:
            base += random.randint(30, 100)
        sales.append({"flavor": f, "count": base})
    return sales

@app.post("/predict")
def predict():
    data = request.get_json(force=True)
    month = data.get("month", "")
    location = data.get("location", "")
    temperature = float(data.get("temperature", 25))
    keywords = data.get("keywords", "")
    result = predict_flavor(month, location, temperature, keywords)
    return jsonify(predicted_flavor=result), 200

@app.get("/sales")
def get_sales():
    day = request.args.get("date")
    if not day:
        return jsonify(error="Missing 'date' query param (YYYY-MM-DD)"), 400
    try:
        datetime.strptime(day, "%Y-%m-%d")
    except ValueError:
        return jsonify(error="Invalid date format, expected YYYY-MM-DD"), 400
    return jsonify(date=day, sales=simulate_sales(day)), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
