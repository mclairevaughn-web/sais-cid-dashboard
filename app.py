
import pandas as pd
import numpy as np
from dash import Dash, html, dcc, Input, Output
import plotly.express as px
import plotly.graph_objects as go

# Load data
df = pd.read_csv("data.csv")

# Helper: KPI card
def kpi_card(title, value, subtitle=None):
    return html.Div([
        html.Div(title, style={"fontSize":14, "color":"#00205B", "fontWeight":"600"}),
        html.Div(value, style={"fontSize":28, "fontWeight":"700"}),
        html.Div(subtitle or "", style={"fontSize":12, "color":"#555"}),
    ], style={
        "border":"1px solid #D9DCE3", "borderRadius":"12px", "padding":"14px 16px",
        "background":"white", "boxShadow":"0 1px 2px rgba(0,0,0,0.05)"
    })

app = Dash(__name__)
app.title = "SAIS Compensation Intelligence Dashboard (CID)"

years = sorted(df["Year"].unique())
regions = [{"label": r, "value": r} for r in sorted(df["Region"].unique())]
sizes = [{"label": s, "value": s} for s in sorted(df["School_Size"].unique())]

app.layout = html.Div(style={"fontFamily":"Inter, Arial, sans-serif","background":"#F7F8FA","padding":"18px"}, children=[
    html.Div([
        html.Div("SAIS × Meridian", style={"fontSize":14,"color":"#6B7280"}),
        html.H1("Compensation Intelligence Dashboard (CID)", style={"margin":"2px 0 8px 0", "color":"#00205B"}),
        html.Div("From Reporting to Insight: Pay Equity • Retention • Engagement", style={"color":"#334155"}),
    ]),

    html.Div(style={"display":"flex","gap":"12px","marginTop":"14px","flexWrap":"wrap"}, children=[
        html.Div([
            html.Div("Year", style={"fontSize":12,"color":"#334155"}),
            dcc.Dropdown([{"label": str(y), "value": y} for y in years], value=years[-1], id="year-dd", clearable=False)
        ], style={"minWidth":"140px","flex":"1"}),
        html.Div([
            html.Div("Region", style={"fontSize":12,"color":"#334155"}),
            dcc.Dropdown(regions, value=[r["value"] for r in regions], id="region-dd", multi=True)
        ], style={"minWidth":"220px","flex":"2"}),
        html.Div([
            html.Div("School Size", style={"fontSize":12,"color":"#334155"}),
            dcc.Dropdown(sizes, value=[s["value"] for s in sizes], id="size-dd", multi=True)
        ], style={"minWidth":"220px","flex":"2"}),
    ]),

    # KPI row
    html.Div(id="kpi-row", style={"display":"grid","gridTemplateColumns":"repeat(5, 1fr)","gap":"12px","marginTop":"14px"}),

    # Charts row 1
    html.Div(style={"display":"grid","gridTemplateColumns":"1fr 1fr","gap":"12px","marginTop":"12px"}, children=[
        dcc.Graph(id="equity-by-role"),
        dcc.Graph(id="retention-vs-satisfaction"),
    ]),

    # Charts row 2
    html.Div(style={"display":"grid","gridTemplateColumns":"1fr 1fr","gap":"12px","marginTop":"12px"}, children=[
        dcc.Graph(id="training-by-region"),
        dcc.Graph(id="usage-and-completeness"),
    ]),

    html.Div("Prototype • Dummy data for demonstration purposes", style={"marginTop":"10px","color":"#6B7280","fontSize":12})
])

def filter_df(year, regions, sizes):
    d = df[df["Year"]==year]
    if regions:
        d = d[d["Region"].isin(regions)]
    if sizes:
        d = d[d["School_Size"].isin(sizes)]
    return d

@app.callback(
    Output("kpi-row","children"),
    Output("equity-by-role","figure"),
    Output("retention-vs-satisfaction","figure"),
    Output("training-by-region","figure"),
    Output("usage-and-completeness","figure"),
    Input("year-dd","value"),
    Input("region-dd","value"),
    Input("size-dd","value"),
)
def update(year, regions_sel, sizes_sel):
    d = filter_df(year, regions_sel, sizes_sel)

    # KPI values
    adoption_rate = 100 * d.groupby(["School_ID"]).agg({"Adoption":"max"}).Adoption.mean()
    training_rate = 100 * (d.groupby(["School_ID"]).agg({"Leaders_Trained":"max","Eligible_Leaders":"max"}).apply(lambda x: x["Leaders_Trained"].sum()/max(1,x["Eligible_Leaders"].sum()), axis=1).mean())
    completeness = 100 * d.groupby(["School_ID"]).agg({"Data_Completeness":"mean"}).Data_Completeness.mean()
    retention = 100 * d.groupby(["School_ID"]).agg({"Retention_Rate":"mean"}).Retention_Rate.mean()
    equity_ratio = d.groupby(["Role"]).agg({"Gender_Pay_Ratio":"mean"}).Gender_Pay_Ratio.mean()

    kpis = [
        kpi_card("Adoption Rate", f"{adoption_rate:0.0f}%", "Schools submitting in Meridian"),
        kpi_card("Training Participation", f"{training_rate:0.0f}%", "Leaders completing training"),
        kpi_card("Data Completeness", f"{completeness:0.0f}%", "Required fields reported"),
        kpi_card("Retention Rate", f"{retention:0.0f}%", "Avg. faculty/admin retention"),
        kpi_card("Gender Pay Ratio", f"{equity_ratio:0.2f}", "Women ÷ Men (avg across roles)"),
    ]

    # Chart: Pay equity by role
    equity = d.groupby(["Role"]).agg({"Median_Pay_Women":"mean","Median_Pay_Men":"mean","Benchmark_Median":"mean"}).reset_index()
    fig1 = go.Figure()
    fig1.add_bar(name="Women", x=equity["Role"], y=equity["Median_Pay_Women"], marker_color="#C6A300")
    fig1.add_bar(name="Men", x=equity["Role"], y=equity["Median_Pay_Men"], marker_color="#00205B")
    fig1.add_scatter(name="Benchmark", x=equity["Role"], y=equity["Benchmark_Median"], mode="lines+markers", marker_color="#64748B")
    fig1.update_layout(title="Median Pay by Role & Gender vs Benchmark", barmode="group", template="plotly_white", margin=dict(l=20,r=20,t=40,b=20))

    # Chart: Retention vs Pay Satisfaction
    by_school = d.groupby(["School_ID","School_Name"]).agg({"Retention_Rate":"mean","Pay_Satisfaction":"mean"}).reset_index()
    fig2 = px.scatter(by_school, x="Pay_Satisfaction", y="Retention_Rate", hover_name="School_Name",
                      labels={"Pay_Satisfaction":"Pay Satisfaction (0-1)","Retention_Rate":"Retention (0-1)"},
                      trendline="ols", template="plotly_white", title="Retention vs Pay Satisfaction")
    fig2.update_traces(marker=dict(size=10, opacity=0.7, line=dict(width=0.5, color="#333")))

    # Chart: Training by region
    tr = d.groupby(["Region","School_ID"]).agg({"Leaders_Trained":"max","Eligible_Leaders":"max"}).reset_index()
    tr["Training_Rate"] = tr["Leaders_Trained"]/tr["Eligible_Leaders"]
    tr_region = tr.groupby("Region")["Training_Rate"].mean().reset_index()
    fig3 = px.bar(tr_region, x="Region", y="Training_Rate", template="plotly_white", title="Average Training Participation by Region")
    fig3.update_yaxes(tickformat=".0%", range=[0,1])

    # Chart: Usage & completeness
    use = d.groupby("School_ID").agg({"Frequency_per_User":"mean","Data_Completeness":"mean"}).reset_index()
    fig4 = px.scatter(use, x="Frequency_per_User", y="Data_Completeness", template="plotly_white",
                      labels={"Frequency_per_user":"Logins per User","Data_Completeness":"Data Completeness"},
                      title="Platform Usage vs Data Completeness")
    fig4.update_yaxes(tickformat=".0%")

    return kpis, fig1, fig2, fig3, fig4

if __name__ == "__main__":
    app.run_server(debug=True)
