import pandas as pd
import plotly.express as px
import dash
from dash import dcc, html, Input, Output

# Load Excel file
df = pd.read_excel("data.xlsx")

# Calculations
df["Revenue"] = df["Consultation_Fee"]
df["Profit"] = df["Revenue"] - df["Cost"]
df["Profit_Margin"] = (df["Profit"] / df["Revenue"]) * 100

# KPIs
def calculate_kpis(filtered_df):
    total_revenue = filtered_df["Revenue"].sum()
    total_cost = filtered_df["Cost"].sum()
    total_profit = filtered_df["Profit"].sum()
    profit_margin = (total_profit / total_revenue) * 100 if total_revenue > 0 else 0
    return total_revenue, total_cost, total_profit, profit_margin

# Dashboard App
app = dash.Dash(__name__)
server = app.server

app.layout = html.Div(style={"backgroundColor":"#0d47a1","color":"white"}, children=[
    html.H1("Financial Risk Management Dashboard - CleanSheet Consulting"),

    # Filters
    html.Div([
        dcc.Dropdown(
            id="doctor_filter",
            options=[{"label": d, "value": d} for d in df["Doctor"].unique()],
            placeholder="Select Doctor",
            multi=True
        ),
        dcc.Dropdown(
            id="service_filter",
            options=[{"label": s, "value": s} for s in df["Service"].unique()],
            placeholder="Select Service",
            multi=True
        ),
        dcc.Dropdown(
            id="payment_filter",
            options=[{"label": p, "value": p} for p in df["Payment_Method"].unique()],
            placeholder="Select Payment Method",
            multi=True
        )
    ], style={"display":"flex","gap":"20px","margin":"20px"}),

    # KPI Cards
    html.Div(id="kpi_cards", style={"display":"flex","justifyContent":"space-around"}),

    # Charts
    dcc.Graph(id="trend_chart"),
    dcc.Graph(id="service_chart"),
    dcc.Graph(id="doctor_chart"),
    dcc.Graph(id="payment_chart")
])

# Callbacks for interactivity
@app.callback(
    [Output("kpi_cards","children"),
     Output("trend_chart","figure"),
     Output("service_chart","figure"),
     Output("doctor_chart","figure"),
     Output("payment_chart","figure")],
    [Input("doctor_filter","value"),
     Input("service_filter","value"),
     Input("payment_filter","value")]
)
def update_dashboard(selected_doctors, selected_services, selected_payments):
    filtered_df = df.copy()
    if selected_doctors:
        filtered_df = filtered_df[filtered_df["Doctor"].isin(selected_doctors)]
    if selected_services:
        filtered_df = filtered_df[filtered_df["Service"].isin(selected_services)]
    if selected_payments:
        filtered_df = filtered_df[filtered_df["Payment_Method"].isin(selected_payments)]

    # KPIs
    total_revenue, total_cost, total_profit, profit_margin = calculate_kpis(filtered_df)
    kpi_cards = [
        html.Div(f"💰 Total Revenue: {total_revenue}", style={"padding":"20px","backgroundColor":"#1565c0","margin":"10px"}),
        html.Div(f"📉 Total Cost: {total_cost}", style={"padding":"20px","backgroundColor":"#1565c0","margin":"10px"}),
        html.Div(f"📈 Total Profit: {total_profit}", style={"padding":"20px","backgroundColor":"#1565c0","margin":"10px"}),
        html.Div(f"⚖️ Profit Margin: {profit_margin:.2f}%", style={"padding":"20px","backgroundColor":"#1565c0","margin":"10px"})
    ]

    # Charts
    trend_fig = px.line(filtered_df, x="Date", y=["Revenue","Cost","Profit"], title="Daily Trend")
    service_fig = px.pie(filtered_df, names="Service", title="Service Mix")
    doctor_fig = px.bar(filtered_df, x="Doctor", y="Revenue", color="Doctor", title="Doctor Performance")
    payment_fig = px.histogram(filtered_df, x="Payment_Method", y="Revenue", title="Payment Method Risk")

    return kpi_cards, trend_fig, service_fig, doctor_fig, payment_fig

if __name__ == "__main__":
    app.run(debug=True)
