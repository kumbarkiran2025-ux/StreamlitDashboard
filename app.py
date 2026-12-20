import streamlit as st
import pandas as pd
from datetime import datetime, timedelta


# ============================================================
# 1. PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="SBL Sales Desk Dashboard",
    layout="wide"
)

st.title("SBL Sales Desk Dashboard")


# ============================================================
# 2. CONFIGURATION
# ============================================================

CSV_PATH = (
    "/Users/Kiran/Documents/Python/AI_Projects/"
    "StreamlitProject/data/Aggregated_Data.csv"
)

METRIC_COLUMNS = [
    "Total_requests",
    "Approved_total",
    "Approved_fullyfilled",
    "Approved_partiallyfilled",
    "Approved_without_fill_data",
    "Rejected_total",
    "Pending_total"
]

METRICS = [
    ("Total Requests", "Total_requests", "#29b5e8"),
    ("Total Approved", "Approved_total", "#FF9F36"),
    ("Fully Filled", "Approved_fullyfilled", "#D45B90"),
    ("Partially Filled", "Approved_partiallyfilled", "#7D44CF")
]

FREQUENCY_MAP = {
    "Daily": "D",
    "Weekly": "W",
    "Monthly": "ME",
    "Quarterly": "Q"
}


# ============================================================
# 3. LOAD DATA
# ============================================================

@st.cache_data
def load_data():

    data = pd.read_csv(CSV_PATH)

    required_columns = ["DATE"] + METRIC_COLUMNS

    missing_columns = [
        column
        for column in required_columns
        if column not in data.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    # Convert DATE to datetime.
    # Numeric timestamps are assumed to be microseconds.

    if pd.api.types.is_numeric_dtype(data["DATE"]):

        data["DATE"] = pd.to_datetime(
            data["DATE"],
            unit="us",
            errors="coerce"
        )

    else:

        data["DATE"] = pd.to_datetime(
            data["DATE"],
            errors="coerce"
        )

    # Remove records with invalid dates
    data = data.dropna(subset=["DATE"]).copy()

    # Ensure metric columns are numeric
    for column in METRIC_COLUMNS:

        data[column] = pd.to_numeric(
            data[column],
            errors="coerce"
        ).fillna(0)

    # Sort by date
    data = data.sort_values("DATE")

    return data


# ============================================================
# 4. CUSTOM QUARTER FUNCTION
# ============================================================

def custom_quarter(date):

    """
    Fiscal calendar:

    Q1: February - April
    Q2: May - July
    Q3: August - October
    Q4: November - January

    Fiscal year ends in January.
    """

    return pd.Timestamp(date).to_period("Q-JAN")


# ============================================================
# 5. DATA AGGREGATION
# ============================================================

def aggregate_data(df, freq):

    if df.empty:
        return pd.DataFrame(columns=METRIC_COLUMNS)

    df = df.copy()

    # Custom quarterly aggregation
    if freq == "Q":

        df["CUSTOM_Q"] = (
            df["DATE"].dt.to_period("Q-JAN")
        )

        aggregated_df = (
            df.groupby("CUSTOM_Q")[METRIC_COLUMNS]
            .sum()
            .sort_index()
        )

    # Daily, Weekly, Monthly aggregation
    else:

        aggregated_df = (
            df.resample(
                freq,
                on="DATE"
            )[METRIC_COLUMNS]
            .sum()
            .sort_index()
        )

    return aggregated_df


def get_weekly_data(df):

    return aggregate_data(df, "W")


def get_monthly_data(df):

    return aggregate_data(df, "ME")


def get_quarterly_data(df):

    return aggregate_data(df, "Q")


# ============================================================
# 6. NUMBER FORMATTING
# ============================================================

def format_with_commas(number):

    return f"{number:,.0f}"


# ============================================================
# 7. CALCULATE DELTA
# ============================================================

def calculate_delta(df, column):

    if df.empty or column not in df.columns:
        return None, None

    if len(df) < 2:
        return None, None

    current_value = df[column].iloc[-1]

    previous_value = df[column].iloc[-2]

    delta = current_value - previous_value

    if previous_value == 0:

        delta_percent = None

    else:

        delta_percent = (
            delta / previous_value
        ) * 100

    return delta, delta_percent


# ============================================================
# 8. CHECK PERIOD COMPLETENESS
# ============================================================

def is_period_complete(
    last_period,
    time_frame,
    available_end_date
):

    today = pd.Timestamp.today().normalize()

    available_end_date = pd.Timestamp(
        available_end_date
    ).normalize()

    if time_frame == "Quarterly":

        period_end = (
            last_period.end_time.normalize()
        )

    elif time_frame == "Weekly":

        period_end = pd.Timestamp(
            last_period
        ).normalize()

    elif time_frame == "Monthly":

        period_end = pd.Timestamp(
            last_period
        ).normalize()

    else:

        period_end = pd.Timestamp(
            last_period
        ).normalize()

    return (
        period_end < today
        and period_end <= available_end_date
    )


# ============================================================
# 9. CREATE METRIC CHART
# ============================================================

def create_metric_chart(
    df,
    column,
    color,
    chart_type,
    height=150,
    time_frame="Daily"
):

    if df.empty:
        return

    chart_data = df[[column]].copy()

    # Format fiscal quarter labels
    if time_frame == "Quarterly":

        chart_data.index = [
            f"FY{period.qyear} Q{period.quarter}"
            for period in chart_data.index
        ]

    if chart_type == "Bar":

        st.bar_chart(
            chart_data,
            y=column,
            color=color,
            height=height
        )

    elif chart_type == "Area":

        st.area_chart(
            chart_data,
            y=column,
            color=color,
            height=height
        )


# ============================================================
# 10. DISPLAY METRIC
# ============================================================

def display_metric(
    col,
    title,
    value,
    df,
    column,
    color,
    time_frame,
    chart_selection,
    available_end_date
):

    with col:

        with st.container(border=True):

            # Calculate delta
            delta, delta_percent = calculate_delta(
                df,
                column
            )

            # Format delta
            if delta is None:

                delta_str = None

            elif delta_percent is None:

                delta_str = (
                    f"{delta:+,.0f} (N/A)"
                )

            else:

                delta_str = (
                    f"{delta:+,.0f} "
                    f"({delta_percent:+.2f}%)"
                )

            # Display metric
            st.metric(
                label=title,
                value=format_with_commas(value),
                delta=delta_str
            )

            # Display chart
            if not df.empty:

                create_metric_chart(
                    df=df,
                    column=column,
                    color=color,
                    chart_type=chart_selection,
                    time_frame=time_frame
                )

                # Check last reporting period
                last_period = df.index[-1]

                if not is_period_complete(
                    last_period,
                    time_frame,
                    available_end_date
                ):

                    st.caption(
                        f"Note: The last "
                        f"{time_frame.lower()} "
                        f"period may be incomplete."
                    )

            else:

                st.info("No data available.")


# ============================================================
# 11. LOAD DATA
# ============================================================

try:

    df = load_data()

except Exception as error:

    st.error(
        f"Error loading data: {error}"
    )

    st.stop()


if df.empty:

    st.warning("No valid records found in the CSV file.")

    st.stop()


# ============================================================
# 12. SIDEBAR INPUT WIDGETS
# ============================================================

with st.sidebar:

    st.title("SBL Desk Dashboard")

    st.header("⚙️ Settings")

    min_date = df["DATE"].min().date()

    max_date = df["DATE"].max().date()

    # Default to latest 365 days
    default_start_date = max(
        min_date,
        max_date - timedelta(days=365)
    )

    client_details = st.selectbox(
        "Select Client Shortcode",
        (
            "IPMYIEA",
            "AGAFBLS",
            "DQYOPY",
            "EWATN",
            "ZQHTPOJ",
            "FFTDS",
            "FDYFC",
            "UUYDRP",
            "CJCRQB",
            "RUCDEVS"
        )
        )
    # Start date
    start_date = st.date_input(
        "Start Date",
        value=default_start_date,
        min_value=min_date,
        max_value=max_date
    )

    # End date
    end_date = st.date_input(
        "End Date",
        value=max_date,
        min_value=min_date,
        max_value=max_date
    )

    # Frequency selection
    time_frame = st.selectbox(
        "Select Time Frame",
        (
            "Daily",
            "Weekly",
            "Monthly",
            "Quarterly"
        )
    
    )
    # Chart selection
    chart_selection = st.selectbox(
        "Select Chart Type",
        (
            "Bar",
            "Area"
        )
    )


# ============================================================
# 13. VALIDATE DATE RANGE
# ============================================================

if start_date > end_date:

    st.error(
        "Start Date cannot be greater than End Date."
    )

    st.stop()


# ============================================================
# 14. FILTER RAW DATA FIRST
# ============================================================

df_filtered_raw = df[
    (df["DATE"].dt.date >= start_date)
    &
    (df["DATE"].dt.date <= end_date)
].copy()


if df_filtered_raw.empty:

    st.warning(
        "No records found for the selected date range."
    )

    st.stop()


# ============================================================
# 15. AGGREGATE DATA
# ============================================================

freq = FREQUENCY_MAP[time_frame]

# All-time aggregated data
df_all_time = aggregate_data(
    df,
    freq
)

# Selected-duration aggregated data
df_filtered = aggregate_data(
    df_filtered_raw,
    freq
)


# ============================================================
# 16. ALL-TIME STATISTICS
# ============================================================

st.subheader("All-Time Statistics")

st.caption(
    "Statistics calculated using the complete dataset."
)

cols = st.columns(4)

for col, (title, column, color) in zip(
    cols,
    METRICS
):

    total_value = df[column].sum()

    display_metric(
        col=col,
        title=title,
        value=total_value,
        df=df_all_time,
        column=column,
        color=color,
        time_frame=time_frame,
        chart_selection=chart_selection,
        available_end_date=max_date
    )


# ============================================================
# 17. SELECTED DURATION
# ============================================================

st.subheader("Selected Duration")

st.write(
    f"**Selected Period:** "
    f"{start_date} to {end_date}"
)

cols = st.columns(4)

for col, (title, column, color) in zip(
    cols,
    METRICS
):

    selected_value = (
        df_filtered_raw[column].sum()
    )

    display_metric(
        col=col,
        title=title,
        value=selected_value,
        df=df_filtered,
        column=column,
        color=color,
        time_frame=time_frame,
        chart_selection=chart_selection,
        available_end_date=end_date
    )


# ============================================================
# 18. DISPLAY DATAFRAME
# ============================================================

with st.expander(
    "See DataFrame (Selected Time Frame)"
):

    st.dataframe(
        df_filtered,
        width="stretch"
    )


# ============================================================
# 19. ADDITIONAL SUMMARY
# ============================================================

st.subheader("Locate Status Summary")

summary_columns = st.columns(3)

summary_metrics = [
    ("Rejected Locates", "Rejected_total"),
    ("Pending Locates", "Pending_total"),
    ("Approved Without Fill Data",
     "Approved_without_fill_data")
]

for col, (title, column) in zip(
    summary_columns,
    summary_metrics
):

    with col:

        st.metric(
            title,
            format_with_commas(
                df_filtered_raw[column].sum()
            )
        )


# ============================================================
# END OF DASHBOARD
# ============================================================