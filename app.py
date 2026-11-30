import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Food Delivery Analytics",
    page_icon="🍔",
    layout="wide",
    initial_sidebar_state="expanded",
)

@st.cache_data
def load_data():
    df = pd.read_csv("food_delivery_cleaned.csv")
    df["Order_Date"] = pd.to_datetime(df["Order_Date"], errors="coerce")
    return df

df = load_data()

st.markdown("""
<style>
.main-title {font-size: 34px; font-weight: 800; margin-bottom: 0;}
.subtitle {color: #8b949e; margin-top: 0;}
.kpi-card {
    padding: 18px 20px;
    border-radius: 14px;
    border: 1px solid rgba(128,128,128,.25);
    background: rgba(128,128,128,.06);
}
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="main-title">🍔 Food Delivery Analytics</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="subtitle">Interactive delivery-performance dashboard</div>',
    unsafe_allow_html=True
)

# Sidebar filters
st.sidebar.header("FILTERS")

cities = sorted(df["City"].dropna().unique().tolist())
weather = sorted(df["Weatherconditions"].dropna().unique().tolist())
traffic = sorted(df["Road_traffic_density"].dropna().unique().tolist())
vehicles = sorted(df["Type_of_vehicle"].dropna().unique().tolist())

selected_city = st.sidebar.multiselect("City", cities, default=cities)
selected_weather = st.sidebar.multiselect("Weatherconditions", weather, default=weather)
selected_traffic = st.sidebar.multiselect("Road traffic density", traffic, default=traffic)
selected_vehicle = st.sidebar.multiselect("Type of vehicle", vehicles, default=vehicles)

date_min = df["Order_Date"].min().date()
date_max = df["Order_Date"].max().date()
date_range = st.sidebar.date_input(
    "Order Date",
    value=(date_min, date_max),
    min_value=date_min,
    max_value=date_max,
)

filtered = df[
    df["City"].isin(selected_city)
    & df["Weatherconditions"].isin(selected_weather)
    & df["Road_traffic_density"].isin(selected_traffic)
    & df["Type_of_vehicle"].isin(selected_vehicle)
].copy()

if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = date_range
    filtered = filtered[
        filtered["Order_Date"].dt.date.between(start_date, end_date)
    ]

# KPI row
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Total Orders", f"{len(filtered):,}")
c2.metric("Avg Delivery Time", f"{filtered['Time_Taken_Min'].mean():.2f} min")
c3.metric("Avg Rating", f"{filtered['Delivery_person_Ratings'].mean():.2f}")
c4.metric("Avg Preparation Time", f"{filtered['Prep_Time_Min'].mean():.2f} min")
c5.metric("Avg Distance", f"{filtered['Distance_km'].mean():.2f} km")

st.divider()

# Row 1
left, right = st.columns(2)

with left:
    city_time = (
        filtered.groupby("City", as_index=False)["Time_Taken_Min"]
        .mean()
        .sort_values("Time_Taken_Min", ascending=False)
    )
    fig = px.bar(
        city_time,
        x="Time_Taken_Min",
        y="City",
        orientation="h",
        title="Average Delivery Time by City",
        labels={"Time_Taken_Min": "Average Delivery Time (min)"},
    )
    fig.update_layout(yaxis={"categoryorder": "total ascending"})
    st.plotly_chart(fig, use_container_width=True)

with right:
    traffic_count = filtered["Road_traffic_density"].value_counts().reset_index()
    traffic_count.columns = ["Road_traffic_density", "Orders"]
    fig = px.pie(
        traffic_count,
        names="Road_traffic_density",
        values="Orders",
        hole=0.55,
        title="Total Orders by Road Traffic Density",
    )
    st.plotly_chart(fig, use_container_width=True)

# Row 2
left, right = st.columns(2)

with left:
    weather_time = (
        filtered.groupby("Weatherconditions", as_index=False)["Time_Taken_Min"]
        .mean()
        .sort_values("Time_Taken_Min", ascending=False)
    )
    fig = px.bar(
        weather_time,
        x="Time_Taken_Min",
        y="Weatherconditions",
        orientation="h",
        title="Average Delivery Time by Weather",
        labels={"Time_Taken_Min": "Average Delivery Time (min)"},
    )
    fig.update_layout(yaxis={"categoryorder": "total ascending"})
    st.plotly_chart(fig, use_container_width=True)

with right:
    traffic_time = (
        filtered.groupby("Road_traffic_density", as_index=False)["Time_Taken_Min"]
        .mean()
        .sort_values("Time_Taken_Min", ascending=False)
    )
    fig = px.bar(
        traffic_time,
        x="Road_traffic_density",
        y="Time_Taken_Min",
        title="Average Delivery Time by Road Traffic Density",
        labels={"Time_Taken_Min": "Average Delivery Time (min)"},
    )
    st.plotly_chart(fig, use_container_width=True)

# Row 3
left, right = st.columns(2)

with left:
    hourly = (
        filtered.groupby("Order_Hour", as_index=False)["Time_Taken_Min"]
        .mean()
        .sort_values("Order_Hour")
    )
    fig = px.line(
        hourly,
        x="Order_Hour",
        y="Time_Taken_Min",
        markers=True,
        title="Average Delivery Time by Order Hour",
        labels={
            "Order_Hour": "Order Hour",
            "Time_Taken_Min": "Average Delivery Time (min)",
        },
    )
    st.plotly_chart(fig, use_container_width=True)

with right:
    festival = filtered["Festival"].value_counts().reset_index()
    festival.columns = ["Festival", "Orders"]
    fig = px.pie(
        festival,
        names="Festival",
        values="Orders",
        hole=0.55,
        title="Festival vs Non-Festival Orders",
    )
    st.plotly_chart(fig, use_container_width=True)

st.subheader("Operational Summary")

summary_cols = [
    "Time_Taken_Min",
    "Prep_Time_Min",
    "Distance_km",
    "Delivery_person_Ratings",
    "Delivery_person_Age",
]
corr = filtered[summary_cols].corr(numeric_only=True)

fig = px.imshow(
    corr,
    text_auto=".2f",
    aspect="auto",
    title="Correlation Heatmap",
)
st.plotly_chart(fig, use_container_width=True)

st.caption(
    "Business focus: identify delivery-time patterns across location, time and "
    "operational conditions to support recurring management decisions."
)
