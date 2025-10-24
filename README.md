
# SAIS Compensation Intelligence Dashboard (CID) – Prototype

This is a runnable Dash app that demonstrates a **school-facing** CID prototype using **dummy data**.
It includes:
- KPI cards (Adoption, Training, Completeness, Retention, Gender Pay Ratio)
- Equity by Role vs Benchmark (bar+line)
- Retention vs Pay Satisfaction (scatter with trendline)
- Training Participation by Region (bar)
- Platform Usage vs Data Completeness (scatter)

## 1) Environment Setup
```bash
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## 2) Run the App
```bash
python app.py
```
Your browser will open at http://127.0.0.1:8050

## 3) Files
- `app.py`    – the Dash app
- `data.csv`  – dummy dataset (24 schools × 3 years × 3 roles)
- `requirements.txt` – minimal dependencies

## 4) Notes
- Filters at the top let you subset by **Year, Region, and School Size**.
- All visuals are computed from the filtered view.
- This prototype is intentionally lightweight. You can later swap `data.csv` with a Meridian export and keep the same field names.
