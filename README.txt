Keyword-driven flavor prediction:
- In the 'Top Keywords' box, type a flavor like: chocolate, mango, pistachio, lemon, cookies and cream, etc.
- If a known flavor is present, prediction returns EXACTLY that flavor.
- Otherwise it falls back to simple rules (season/temperature).

Run frontend (Demo Mode):
  pip install -r requirements.txt
  streamlit run streamlit_app_keywords.py

Optional backend:
  python app_keywords.py
  (In the app, set API URL to http://127.0.0.1:5000 and turn off Demo Mode.)
