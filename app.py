import os
from pathlib import Path

import pandas as pd
import streamlit as st
import plotly.express as px

# -----------------------------
# Page configuration
# -----------------------------
st.set_page_config(
    page_title="University Student Dashboard",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# -----------------------------
# Constants
# -----------------------------
DATA_FILE = "university_student_data.csv"
DEPARTMENT_COLUMNS = [
    "Engineering Enrolled",
    "Business Enrolled",
    "Arts Enrolled",
    "Science Enrolled",
]

DEPARTMENT_LABELS = {
    "Engineering Enrolled": "Engineering",
    "Business Enrolled": "Business",
    "Arts Enrolled": "Arts",
    "Science Enrolled": "Science",
}


# -----------------------------
# Helper functions
# -----------------------------
@st.cache_data(show_spinner=False)
def load_data(file_path: str | object) -> pd.DataFrame:
    df = pd.read_csv(file_path)

    expected_columns = [
        "Year",
        "Term",
        "Applications",
        "Admitted",
        "Enrolled",
        "Retention Rate (%)",
        "Student Satisfaction (%)",
        "Engineering Enrolled",
        "Business Enrolled",
        "Arts Enrolled",
        "Science Enrolled",
    ]

    missing = [c for c in expected_columns if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    numeric_cols = [c for c in df.columns if c != "Term"]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df["Year"] = df["Year"].astype("Int64")
    df["Term"] = df["Term"].astype(str).str.strip()

    df = df.sort_values(["Year", "Term"]).reset_index(drop=True)
    return df


def build_department_long(df: pd.DataFrame) -> pd.DataFrame:
    long_df = df.melt(
        id_vars=["Year", "Term"],
        value_vars=DEPARTMENT_COLUMNS,
        var_name="Department",
        value_name="Enrolled Students",
    )
    long_df["Department"] = long_df["Department"].map(DEPARTMENT_LABELS)
    return long_df


def safe_divide(numerator: float, denominator: float) -> float:
    if denominator in (0, None) or pd.isna(denominator):
        return 0.0
    return float(numerator) / float(denominator)


def format_pct(value: float) -> str:
    return f"{value:.1f}%"


# -----------------------------
# Header
# -----------------------------
st.title("🎓 University Student Data Dashboard")
st.caption(
    "Interactive analysis of applications, admissions, enrollment, retention, satisfaction, and department-level enrollment."
)

# -----------------------------
# Data loading
# -----------------------------
uploaded_file = st.sidebar.file_uploader(
    "Upload the CSV file (optional if the file is already in the project folder)",
    type=["csv"],
)

data_path = None
if uploaded_file is not None:
    data_path = uploaded_file
elif Path(DATA_FILE).exists():
    data_path = DATA_FILE

if data_path is None:
    st.info(
        "Upload **university_student_data.csv** from the sidebar or place it in the same folder as app.py."
    )
    st.stop()

try:
    df = load_data(data_path)
except Exception as exc:
    st.error(f"Could not load the dataset: {exc}")
    st.stop()

# -----------------------------
# Sidebar filters
# -----------------------------
st.sidebar.header("Filters")

available_years = sorted(df["Year"].dropna().unique().tolist())
available_terms = sorted(df["Term"].dropna().unique().tolist())
available_departments = ["Engineering", "Business", "Arts", "Science"]

selected_years = st.sidebar.multiselect(
    "Year",
    options=available_years,
    default=available_years,
)

selected_terms = st.sidebar.multiselect(
    "Term",
    options=available_terms,
    default=available_terms,
)

selected_departments = st.sidebar.multiselect(
    "Department",
    options=available_departments,
    default=available_departments,
)

if not selected_years:
    st.warning("Select at least one year.")
    st.stop()

if not selected_terms:
    st.warning("Select at least one term.")
    st.stop()

filtered_df = df[
    df["Year"].isin(selected_years) &
    df["Term"].isin(selected_terms)
].copy()

filtered_dept_df = build_department_long(filtered_df)
filtered_dept_df = filtered_dept_df[filtered_dept_df["Department"].isin(selected_departments)].copy()

# -----------------------------
# KPIs
# -----------------------------
total_applications = filtered_df["Applications"].sum()
total_admitted = filtered_df["Admitted"].sum()
total_enrolled = filtered_df["Enrolled"].sum()
avg_retention = filtered_df["Retention Rate (%)"].mean()
avg_satisfaction = filtered_df["Student Satisfaction (%)"].mean()

admission_rate = safe_divide(total_admitted, total_applications) * 100
enrollment_rate = safe_divide(total_enrolled, total_admitted) * 100

st.subheader("Key Metrics")

kpi_cols = st.columns(6)
kpi_cols[0].metric("Applications", f"{total_applications:,.0f}")
kpi_cols[1].metric("Admitted", f"{total_admitted:,.0f}")
kpi_cols[2].metric("Enrolled", f"{total_enrolled:,.0f}")
kpi_cols[3].metric("Avg. Retention", format_pct(avg_retention))
kpi_cols[4].metric("Avg. Satisfaction", format_pct(avg_satisfaction))
kpi_cols[5].metric("Admission Rate", format_pct(admission_rate))

st.caption(f"Enrollment rate: {format_pct(enrollment_rate)}")

# -----------------------------
# Tabs
# -----------------------------
tab1, tab2, tab3, tab4, tab5 = st.tabs(
    [
        "Overview",
        "Retention",
        "Satisfaction",
        "Departments",
        "Filtered Data",
    ]
)

# -----------------------------
# Overview tab
# -----------------------------
with tab1:
    c1, c2 = st.columns(2)

    with c1:
        year_term_summary = (
            filtered_df.groupby(["Year", "Term"], as_index=False)[
                ["Applications", "Admitted", "Enrolled"]
            ]
            .sum()
            .sort_values(["Year", "Term"])
        )

        fig_overview = px.bar(
            year_term_summary,
            x="Year",
            y=["Applications", "Admitted", "Enrolled"],
            barmode="group",
            color_discrete_sequence=px.colors.qualitative.Set2,
            title="Applications, Admitted, and Enrolled by Year",
        )
        fig_overview.update_layout(legend_title_text="Indicator")
        st.plotly_chart(fig_overview, use_container_width=True)

    with c2:
        term_summary = (
            filtered_df.groupby("Term", as_index=False)[
                ["Applications", "Admitted", "Enrolled", "Retention Rate (%)", "Student Satisfaction (%)"]
            ]
            .mean()
            .sort_values("Term")
        )

        donut = px.pie(
            term_summary,
            names="Term",
            values="Enrolled",
            hole=0.55,
            title="Enrollment Share by Term",
        )
        donut.update_traces(textposition="inside", textinfo="percent+label")
        st.plotly_chart(donut, use_container_width=True)

    st.markdown("### Quick Summary")
    left, right = st.columns(2)
    with left:
        st.write("**Years selected:**", ", ".join(map(str, selected_years)))
        st.write("**Terms selected:**", ", ".join(selected_terms))
    with right:
        st.write("**Departments selected:**", ", ".join(selected_departments))
        st.write("**Filtered rows:**", len(filtered_df))

# -----------------------------
# Retention tab
# -----------------------------
with tab2:
    st.markdown("### Retention Rate Trends Over Time")

    retention_year = (
        filtered_df.groupby("Year", as_index=False)["Retention Rate (%)"]
        .mean()
        .sort_values("Year")
    )

    if len(selected_terms) > 1:
        retention_term = (
            filtered_df.groupby(["Year", "Term"], as_index=False)["Retention Rate (%)"]
            .mean()
            .sort_values(["Year", "Term"])
        )
        fig_retention = px.line(
            retention_term,
            x="Year",
            y="Retention Rate (%)",
            color="Term",
            markers=True,
            title="Retention Rate by Year and Term",
        )
    else:
        fig_retention = px.line(
            retention_year,
            x="Year",
            y="Retention Rate (%)",
            markers=True,
            title="Average Retention Rate by Year",
        )

    fig_retention.update_yaxes(range=[0, 100])
    st.plotly_chart(fig_retention, use_container_width=True)

    retention_table = retention_year.copy()
    retention_table["Retention Rate (%)"] = retention_table["Retention Rate (%)"].round(2)
    st.dataframe(retention_table, use_container_width=True, hide_index=True)

# -----------------------------
# Satisfaction tab
# -----------------------------
with tab3:
    st.markdown("### Student Satisfaction Scores by Year")

    satisfaction_year = (
        filtered_df.groupby("Year", as_index=False)["Student Satisfaction (%)"]
        .mean()
        .sort_values("Year")
    )

    if len(selected_terms) > 1:
        satisfaction_term = (
            filtered_df.groupby(["Year", "Term"], as_index=False)["Student Satisfaction (%)"]
            .mean()
            .sort_values(["Year", "Term"])
        )
        fig_satisfaction = px.bar(
            satisfaction_term,
            x="Year",
            y="Student Satisfaction (%)",
            color="Term",
            barmode="group",
            title="Student Satisfaction by Year and Term",
        )
    else:
        fig_satisfaction = px.bar(
            satisfaction_year,
            x="Year",
            y="Student Satisfaction (%)",
            title="Average Student Satisfaction by Year",
        )

    fig_satisfaction.update_yaxes(range=[0, 100])
    st.plotly_chart(fig_satisfaction, use_container_width=True)

    st.markdown("### Admission Funnel Totals")
    funnel_df = pd.DataFrame(
        {
            "Stage": ["Applications", "Admitted", "Enrolled"],
            "Count": [total_applications, total_admitted, total_enrolled],
        }
    )
    fig_funnel = px.funnel(
        funnel_df,
        x="Count",
        y="Stage",
        title="Overall Admission Funnel",
    )
    st.plotly_chart(fig_funnel, use_container_width=True)

# -----------------------------
# Departments tab
# -----------------------------
with tab4:
    st.markdown("### Enrollment by Department")

    if filtered_dept_df.empty:
        st.warning("No department data is available for the current selection.")
    else:
        dept_summary = (
            filtered_dept_df.groupby("Department", as_index=False)["Enrolled Students"]
            .sum()
            .sort_values("Enrolled Students", ascending=False)
        )

        c1, c2 = st.columns(2)

        with c1:
            fig_dept_bar = px.bar(
                dept_summary,
                x="Department",
                y="Enrolled Students",
                title="Total Enrollment by Department",
            )
            st.plotly_chart(fig_dept_bar, use_container_width=True)

        with c2:
            fig_dept_pie = px.pie(
                dept_summary,
                names="Department",
                values="Enrolled Students",
                hole=0.55,
                title="Department Enrollment Share",
            )
            fig_dept_pie.update_traces(textposition="inside", textinfo="percent+label")
            st.plotly_chart(fig_dept_pie, use_container_width=True)

        dept_year = (
            filtered_dept_df.groupby(["Year", "Department"], as_index=False)["Enrolled Students"]
            .sum()
            .sort_values(["Year", "Department"])
        )
        fig_dept_line = px.line(
            dept_year,
            x="Year",
            y="Enrolled Students",
            color="Department",
            markers=True,
            title="Department Enrollment Trends Over Time",
        )
        st.plotly_chart(fig_dept_line, use_container_width=True)

# -----------------------------
# Data tab
# -----------------------------
with tab5:
    st.markdown("### Filtered Dataset")
    st.dataframe(filtered_df, use_container_width=True, hide_index=True)

    csv = filtered_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="Download filtered data as CSV",
        data=csv,
        file_name="filtered_university_student_data.csv",
        mime="text/csv",
    )

# -----------------------------
# Footer
# -----------------------------
st.divider()
st.caption("Built for the Data Visualization and Dashboard Deployment activity using Streamlit.")