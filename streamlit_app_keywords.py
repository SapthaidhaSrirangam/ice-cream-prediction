# streamlit_app_keywords.py
import re
import streamlit as st
import requests
from datetime import datetime, date
import pandas as pd

st.set_page_config(page_title="Ice Cream Flavor Predictor + Daily Sales", page_icon="🍦", layout="centered")

# ---------------- Settings ----------------
API_URL = ""
if "DEMO_MODE" not in st.session_state:
    st.session_state["DEMO_MODE"] = True  # default to Demo Mode

FLAVORS = [
    "Vanilla", "Chocolate", "Strawberry", "Mango", "Pistachio",
    "Lemon", "Coffee", "Butterscotch", "Blueberry", "Mint", "Cookies & Cream"
]

# Helper: normalize text
def norm(s: str) -> str:
    return re.sub(r"[^a-z0-9& ]+", " ", s.lower()).strip()

# Try to pick flavor from keywords first
def flavor_from_keywords(text: str):
    t = norm(text)
    checks = [
        ("Cookies & Cream", ["cookies & cream", "cookies and cream", "cookies", "oreo"]),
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

# Demo predictor: keyword > season/temp fallback
def demo_predict(month: str, location: str, temperature: float, keywords: str) -> str:
    chosen = flavor_from_keywords(keywords)
    if chosen:
        return chosen

    # Seasonal keyword fallback
    text = keywords.lower()
    if "summer" in text:
        return "Mango"
    if "winter" in text:
        return "Chocolate"
    if "rainy" in text or "monsoon" in text:
        return "Mint"
    if "spring" in text:
        return "Vanilla"
    if "autumn" in text:
        return "Butterscotch"

    # Month-based fallback
    m = month.lower()
    if m in ["march", "april", "may"]:
        return "Mango"
    if m in ["june", "july", "august"]:
        return "Lemon"
    if m in ["september", "october", "november"]:
        return "Chocolate"
    if m in ["december", "january", "february"]:
        return "Chocolate"

    # Temperature fallback
    if temperature <= 18:
        return "Chocolate"
    if temperature >= 30:
        return "Lemon"

    return "Vanilla"

def demo_daily_sales(day: str) -> pd.DataFrame:
    import random, hashlib
    seed = int(hashlib.md5(day.encode()).hexdigest(), 16) % (2**32 - 1)
    random.seed(seed)
    sales = []
    month = int(day.split("-")[1])
    for f in FLAVORS:
        base = random.randint(40, 120)
        if f == "Mango" and month in [4,5,6,7]:
            base += random.randint(60, 160)
        if f in ["Chocolate", "Coffee"] and month in [11,12,1,2]:
            base += random.randint(40, 120)
        if f == "Lemon" and month in [4,5,6,7,8]:
            base += random.randint(30, 100)
        sales.append({"flavor": f, "count": base})
    df = pd.DataFrame(sales).sort_values("count", ascending=False)
    return df

# ---------------- UI ----------------
st.title("🍦 Ice Cream Flavor Predictor")
st.caption("Select a season, city, or type a keyword (e.g., chocolate, mango). The prediction matches your keyword or uses season/temperature logic.")

with st.expander("⚙️ Settings", expanded=False):
    st.session_state["DEMO_MODE"] = st.toggle("Use Demo Mode (no API)", value=st.session_state["DEMO_MODE"])
    API_URL = st.text_input("API URL (optional, for /predict and /sales)", value=API_URL, placeholder="http://127.0.0.1:5000")

tab1, tab2 = st.tabs(["🔮 Predict Flavor", "📊 Daily Sales by Flavor"])

# --------- Tab 1: Predict ---------
with tab1:
    months = ["January","February","March","April","May","June","July","August","September","October","November","December"]
    current_month_name = months[datetime.now().month - 1]

    with st.form("predict_form"):
        c1, c2 = st.columns(2)
        with c1:
            month = st.selectbox("Month", options=months, index=months.index(current_month_name))
        with c2:
            # Location dropdown
            locations = [
                "Delhi", "Mumbai", "Chennai", "Kolkata", "Bengaluru", 
                "Hyderabad", "Pune", "Ahmedabad", "Jaipur", "Lucknow", 
                "Surat", "Bhopal", "Indore", "Chandigarh", "Nagpur"
            ]
            location = st.selectbox("Location", options=locations, index=0)

        # Seasonal keywords
        c3, c4 = st.columns(2)
        with c3:
            temperature = st.number_input("Temperature (°C)", min_value=-20.0, max_value=55.0, value=33.0, step=0.1)
        with c4:
            season_keywords = {
                "Summer ☀️": "summer cool",
                "Winter ❄️": "winter warm",
                "Rainy/Monsoon 🌧️": "rainy chill",
                "Spring 🌸": "spring bloom",
                "Autumn 🍂": "autumn delight"
            }
            selected_season = st.selectbox("Season", list(season_keywords.keys()), index=0)
            keywords = st.text_input("Top Keywords (no #)", value=season_keywords[selected_season],
                                     help="Example: chocolate, mango, pistachio, lemon, cookies and cream")

        submitted = st.form_submit_button("Predict", use_container_width=True)

    if submitted:
        if st.session_state.get("DEMO_MODE", True) or not API_URL.strip():
            flavor = demo_predict(month, location, float(temperature), keywords)
            st.success(f"Predicted Trending Flavor in {location}: {flavor} 🍧")
        else:
            root = API_URL.strip().rstrip("/")
            payload = {"month": month, "location": location, "temperature": float(temperature), "keywords": keywords}
            try:
                r = requests.post(f"{root}/predict", json=payload, timeout=15)
                if r.status_code == 200:
                    data = r.json()
                    flavor = data.get("predicted_flavor")
                    st.success(f"Predicted Trending Flavor in {location}: {flavor} 🍧")
                else:
                    st.error(f"API error: HTTP {r.status_code} - {r.text}")
            except requests.exceptions.RequestException as e:
                st.error(f"Failed to reach API: {e}")

# --------- Tab 2: Sales ---------
with tab2:
    day = st.date_input("Select date", value=date.today(), format="YYYY-MM-DD")
    day_str = day.strftime("%Y-%m-%d")
    if st.session_state.get("DEMO_MODE", True) or not API_URL.strip():
        df = demo_daily_sales(day_str)
    else:
        root = API_URL.strip().rstrip("/")
        try:
            r = requests.get(f"{root}/sales", params={"date": day_str}, timeout=15)
            if r.status_code != 200:
                r = requests.post(f"{root}/sales", json={"date": day_str}, timeout=15)
            if r.status_code == 200:
                j = r.json()
                sales = j.get("sales", [])
                df = pd.DataFrame(sales)
                if not df.empty:
                    df = df.sort_values("count", ascending=False)
            else:
                st.error(f"API error: HTTP {r.status_code} - {r.text}")
                df = None
        except requests.exceptions.RequestException as e:
            st.error(f"Failed to reach API: {e}")
            df = None

    if df is not None and not df.empty:
        st.dataframe(df, use_container_width=True)
        st.bar_chart(df.set_index("flavor")["count"])
        csv = df.to_csv(index=False).encode("utf-8")
        st.download_button("Download CSV", data=csv, file_name=f"sales_{day_str}.csv", mime="text/csv")
    else:
        st.info("No sales data available for this date.")

