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

# ---------- Theme ----------
st.markdown("""
<style>
    .block-container {padding-top: 1.5rem; padding-bottom: 2rem;}
    .hero {
        padding: 22px 28px;
        border-radius: 18px;
        background: linear-gradient(135deg, #101827 0%, #172554 100%);
        border: 1px solid rgba(255,255,255,.10);
        margin-bottom: 18px;
    }
    .hero h1 {margin: 0; color: white; font-size: 2.1rem;}
    .hero p {margin: 6px 0 0; color: #cbd5e1;}
    .section-title {font-size: 1.25rem; font-weight: 700; margin: 8px 0 12px;}
    .insight {
        padding: 14px 16px;
        border-radius: 12px;
        background: rgba(59,130,246,.08);
        border-left: 4px solid #3b82f6;
        margin-bottom: 10px;
    }
    .small-note {color: #64748b; font-size: .9rem;}
</style>
""", unsafe_allow_html=True)

# ---------- Sidebar ----------
st.sidebar.markdown("## 🎛️ Filters")
st.sidebar.caption("Change any filter below. All KPIs and charts update automatically.")

cities = sorted(df["City"].dropna().unique().tolist())
weather_options = sorted(df["Weatherconditions"].dropna().unique().tolist())
traffic_options = sorted(df["Road_traffic_density"].dropna().unique().tolist())
vehicle_options = sorted(df["Type_of_vehicle"].dropna().unique().tolist())

min_date = df["Order_Date"].min().date()
max_date = df["Order_Date"].max().date()

# Keep widget values stable across Streamlit reruns.
if "filter_reset" not in st.session_state:
    st.session_state.filter_reset = 0

def reset_filters():
    st.session_state["city_filter"] = cities
    st.session_state["weather_filter"] = weather_options
    st.session_state["traffic_filter"] = traffic_options
    st.session_state["vehicle_filter"] = vehicle_options
    st.session_state["date_filter"] = (min_date, max_date)
    st.session_state.filter_reset += 1

# Initialize filter state once.
if "city_filter" not in st.session_state:
    reset_filters()

selected_city = st.sidebar.multiselect(
    "City",
    options=cities,
    key="city_filter",
    help="Select one or more cities."
)

selected_weather = st.sidebar.multiselect(
    "Weather conditions",
    options=weather_options,
    key="weather_filter",
    help="Select one or more weather conditions."
)

selected_traffic = st.sidebar.multiselect(
    "Road traffic density",
    options=traffic_options,
    key="traffic_filter",
    help="Select one or more traffic levels."
)

selected_vehicle = st.sidebar.multiselect(
    "Type of vehicle",
    options=vehicle_options,
    key="vehicle_filter",
    help="Select one or more vehicle types."
)

date_range = st.sidebar.date_input(
    "Order date",
    key="date_filter",
    min_value=min_date,
    max_value=max_date,
    help="Choose a start and end date."
)

st.sidebar.button(
    "🔄 Reset Filters",
    use_container_width=True,
    on_click=reset_filters,
)

# Apply all selected filters together.
filtered = df[
    df["City"].isin(selected_city)
    & df["Weatherconditions"].isin(selected_weather)
    & df["Road_traffic_density"].isin(selected_traffic)
    & df["Type_of_vehicle"].isin(selected_vehicle)
].copy()

if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
    filtered = filtered[
        filtered["Order_Date"].dt.date.between(date_range[0], date_range[1])
    ]

st.sidebar.markdown("---")
st.sidebar.metric("Filtered Orders", f"{len(filtered):,}")

# ---------- Empty filter state ----------
if filtered.empty:
    st.warning("⚠️ No records match the selected filters. Please select at least one value in each filter or click **Reset Filters**.")
    st.stop()

# ---------- Header ----------
st.markdown("""
<div class="hero">
    <h1>🍔 Food Delivery Analytics</h1>
    <p>Interactive dashboard for delivery performance, customer experience and operational patterns</p>
</div>
""", unsafe_allow_html=True)

# ---------- Navigation ----------
tab1, tab2, tab3, tab4 = st.tabs(
    ["📊 Executive Overview", "📍 Performance Analysis",
     "🚦 Operational Analysis", "🔎 Data Quality"]
)

# ---------- KPI helpers ----------
def safe_mean(col):
    return filtered[col].mean() if len(filtered) else 0

def safe_count():
    return len(filtered)

# ---------- Tab 1 ----------
with tab1:
    st.markdown('<div class="section-title">Executive KPIs</div>', unsafe_allow_html=True)

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Total Orders", f"{safe_count():,}")
    c2.metric("Avg Delivery Time", f"{safe_mean('Time_Taken_Min'):.2f} min")
    c3.metric("Avg Rating", f"{safe_mean('Delivery_person_Ratings'):.2f}")
    c4.metric("Avg Preparation", f"{safe_mean('Prep_Time_Min'):.2f} min")
    c5.metric("Avg Distance", f"{safe_mean('Distance_km'):.2f} km")

    st.divider()

    a, b = st.columns(2)

    with a:
        city_time = (
            filtered.groupby("City", as_index=False)["Time_Taken_Min"]
            .mean().sort_values("Time_Taken_Min")
        )
        fig = px.bar(
            city_time, x="Time_Taken_Min", y="City", orientation="h",
            title="Average Delivery Time by City",
            labels={"Time_Taken_Min": "Minutes", "City": ""}
        )
        fig.update_layout(height=380)
        st.plotly_chart(fig, use_container_width=True)

    with b:
        traffic = filtered["Road_traffic_density"].value_counts().reset_index()
        traffic.columns = ["Road_traffic_density", "Orders"]
        fig = px.pie(
            traffic, names="Road_traffic_density", values="Orders",
            hole=.55, title="Order Mix by Road Traffic Density"
        )
        fig.update_layout(height=380)
        st.plotly_chart(fig, use_container_width=True)

# ---------- Tab 2 ----------
with tab2:
    st.markdown('<div class="section-title">Performance Analysis</div>', unsafe_allow_html=True)

    a, b = st.columns(2)

    with a:
        weather_time = (
            filtered.groupby("Weatherconditions", as_index=False)["Time_Taken_Min"]
            .mean().sort_values("Time_Taken_Min")
        )
        fig = px.bar(
            weather_time, x="Time_Taken_Min", y="Weatherconditions",
            orientation="h", title="Average Delivery Time by Weather",
            labels={"Time_Taken_Min": "Minutes", "Weatherconditions": ""}
        )
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)

    with b:
        hourly = (
            filtered.groupby("Order_Hour", as_index=False)["Time_Taken_Min"]
            .mean().sort_values("Order_Hour")
        )
        fig = px.line(
            hourly, x="Order_Hour", y="Time_Taken_Min",
            markers=True, title="Average Delivery Time by Order Hour",
            labels={"Order_Hour": "Hour", "Time_Taken_Min": "Minutes"}
        )
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Customer Experience")
    a, b = st.columns(2)

    with a:
        rating = (
            filtered.groupby("Weatherconditions", as_index=False)
            ["Delivery_person_Ratings"].mean()
        )
        fig = px.bar(
            rating, x="Weatherconditions", y="Delivery_person_Ratings",
            title="Average Rating by Weather",
            labels={"Delivery_person_Ratings": "Rating", "Weatherconditions": ""}
        )
        st.plotly_chart(fig, use_container_width=True)

    with b:
        dist = (
            filtered.groupby("Type_of_vehicle", as_index=False)["Distance_km"]
            .mean().sort_values("Distance_km", ascending=False)
        )
        fig = px.bar(
            dist, x="Type_of_vehicle", y="Distance_km",
            title="Average Delivery Distance by Vehicle",
            labels={"Distance_km": "Distance (km)", "Type_of_vehicle": ""}
        )
        st.plotly_chart(fig, use_container_width=True)

# ---------- Tab 3 ----------
with tab3:
    st.markdown('<div class="section-title">Operational Analysis</div>', unsafe_allow_html=True)

    a, b = st.columns(2)

    with a:
        traffic_time = (
            filtered.groupby("Road_traffic_density", as_index=False)
            ["Time_Taken_Min"].mean()
            .sort_values("Time_Taken_Min", ascending=False)
        )
        fig = px.bar(
            traffic_time, x="Road_traffic_density", y="Time_Taken_Min",
            title="Average Delivery Time by Traffic Density",
            labels={"Time_Taken_Min": "Minutes", "Road_traffic_density": ""}
        )
        st.plotly_chart(fig, use_container_width=True)

    with b:
        festival = filtered["Festival"].value_counts().reset_index()
        festival.columns = ["Festival", "Orders"]
        fig = px.pie(
            festival, names="Festival", values="Orders",
            hole=.55, title="Festival vs Non-Festival Orders"
        )
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Operational Relationships")
    corr_cols = [
        "Time_Taken_Min", "Prep_Time_Min", "Distance_km",
        "Delivery_person_Ratings", "Delivery_person_Age"
    ]
    corr = filtered[corr_cols].corr(numeric_only=True)
    fig = px.imshow(
        corr, text_auto=".2f", aspect="auto",
        title="Correlation Heatmap"
    )
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("""
    <div class="insight">
    <b>Management focus:</b> Use the filters above to compare delivery performance
    across cities, weather, traffic and vehicle types and identify recurring
    operational patterns.
    </div>
    """, unsafe_allow_html=True)

# ---------- Tab 4 ----------
with tab4:
    st.markdown('<div class="section-title">Data Quality Snapshot</div>', unsafe_allow_html=True)

    quality = pd.DataFrame({
        "Metric": [
            "Rows in filtered dataset",
            "Columns",
            "Missing values",
            "Duplicate rows",
        ],
        "Value": [
            f"{len(filtered):,}",
            f"{len(filtered.columns)}",
            f"{int(filtered.isna().sum().sum()):,}",
            f"{int(filtered.duplicated().sum()):,}",
        ]
    })
    st.dataframe(quality, use_container_width=True, hide_index=True)

    st.subheader("Filtered Data Preview")
    st.dataframe(
        filtered.head(100),
        use_container_width=True,
        hide_index=True
    )

st.divider()
st.markdown(
    '<div class="small-note">Food Delivery Analytics • Python + Streamlit + Plotly</div>',
    unsafe_allow_html=True
)
