import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

st.set_page_config(
    page_title="Student Screen Time Dashboard",
    page_icon="📊",
    layout="wide"
)

DATA_PATH = "/content/drive/MyDrive/Student screen time and Academic performance/cleaned_student_data.csv"

@st.cache_data
def load_data():
    return pd.read_csv(DATA_PATH)

df = load_data()

st.title("Student Screen Time, Sleep and Academic Performance")
st.caption("Interactive descriptive dashboard")

# Sidebar filters
st.sidebar.header("Filters")

def filter_options(column):
    if column in df.columns:
        values = sorted(df[column].dropna().astype(str).unique().tolist())
        return st.sidebar.multiselect(
            column.replace("_", " ").title(),
            values,
            default=values
        )
    return None

filtered = df.copy()

for col in [
    "gender",
    "year_of_study",
    "major_category",
    "residence_type",
    "chronotype",
    "primary_device",
    "semester_type"
]:
    selected = filter_options(col)
    if selected is not None:
        filtered = filtered[filtered[col].astype(str).isin(selected)]

# Numeric range filters
for col, label in [
    ("daily_screen_time_hours", "Daily screen time (hours)"),
    ("avg_sleep_hours_weekday", "Weekday sleep (hours)"),
    ("cgpa", "CGPA")
]:
    if col in filtered.columns and filtered[col].notna().any():
        min_val = float(filtered[col].min())
        max_val = float(filtered[col].max())

        if min_val < max_val:
            selected_range = st.sidebar.slider(
                label,
                min_value=min_val,
                max_value=max_val,
                value=(min_val, max_val)
            )
            filtered = filtered[
                filtered[col].between(selected_range[0], selected_range[1])
            ]

if filtered.empty:
    st.warning("No records match the selected filters.")
    st.stop()

# KPIs
c1, c2, c3, c4 = st.columns(4)

c1.metric("Students", f"{len(filtered):,}")
c2.metric("Mean daily screen time", f"{filtered['daily_screen_time_hours'].mean():.2f} hrs")
c3.metric("Mean weekday sleep", f"{filtered['avg_sleep_hours_weekday'].mean():.2f} hrs")
c4.metric("Mean CGPA", f"{filtered['cgpa'].mean():.2f}")

st.divider()

# Charts
left, right = st.columns(2)

with left:
    fig = px.histogram(
        filtered,
        x="daily_screen_time_hours",
        nbins=25,
        title="Daily Screen-Time Distribution",
        labels={"daily_screen_time_hours": "Daily screen time (hours)"}
    )
    st.plotly_chart(fig, use_container_width=True)

with right:
    fig = px.scatter(
        filtered,
        x="daily_screen_time_hours",
        y="cgpa",
        color="gender" if "gender" in filtered.columns else None,
        hover_data=["age", "year_of_study", "major_category"],
        title="Daily Screen Time vs CGPA"
    )
    st.plotly_chart(fig, use_container_width=True)

left, right = st.columns(2)

with left:
    fig = px.box(
        filtered,
        x="primary_device",
        y="cgpa",
        title="CGPA by Primary Device"
    )
    st.plotly_chart(fig, use_container_width=True)

with right:
    fig = px.scatter(
        filtered,
        x="avg_sleep_hours_weekday",
        y="cgpa",
        color="daily_screen_time_hours",
        hover_data=["weekly_study_hours", "sleep_quality_score"],
        title="Weekday Sleep vs CGPA"
    )
    st.plotly_chart(fig, use_container_width=True)

# Summary tables
st.subheader("Summary by Year of Study")
if "year_of_study" in filtered.columns:
    summary = filtered.groupby("year_of_study", dropna=False).agg(
        students=("cgpa", "size"),
        mean_screen_time=("daily_screen_time_hours", "mean"),
        mean_sleep=("avg_sleep_hours_weekday", "mean"),
        mean_cgpa=("cgpa", "mean")
    ).reset_index()
    st.dataframe(summary.round(2), use_container_width=True)

st.subheader("Filtered Dataset")
st.dataframe(filtered, use_container_width=True)

csv = filtered.to_csv(index=False).encode("utf-8")
st.download_button(
    "Download filtered data as CSV",
    data=csv,
    file_name="filtered_student_data.csv",
    mime="text/csv"
)
