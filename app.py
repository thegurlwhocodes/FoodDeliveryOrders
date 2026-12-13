from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import streamlit as st

# ---------- Page setup ----------
st.set_page_config(page_title="Food Delivery Dashboard", page_icon="🛵", layout="wide")

NAVY, CREAM, CORAL, SAND = "#14213D", "#FBF5E9", "#E8685A", "#C9A66B"
CITY_COLORS = {"Karachi": NAVY, "Lahore": CORAL, "Islamabad": SAND}
SLOT_COLORS = {"Lunch": SAND, "Dinner": NAVY, "Late Night": CORAL}
STATUS_COLORS = {"Delivered": NAVY, "Cancelled": CORAL}
SLOT_ORDER = ["Lunch", "Dinner", "Late Night"]

# Chart style that matches the app theme
sns.set_theme(
    style="whitegrid",
    rc={
        "figure.facecolor": CREAM, "axes.facecolor": CREAM, "grid.color": "#E8DDC8",
        "axes.edgecolor": NAVY, "axes.labelcolor": NAVY, "text.color": NAVY,
        "xtick.color": NAVY, "ytick.color": NAVY, "legend.facecolor": CREAM,
    },
)

# Default data path: the CSV file sits in the same folder as app.py
DATA_PATH = Path(__file__).parent / "food_delivery_orders.csv"


# ---------- Load and clean data (same steps as the notebook) ----------
@st.cache_data
def load_data(path):
    df = pd.read_csv(path)
    for col in ["City", "Time_Slot", "Status"]:
        df[col] = df[col].str.strip().str.title()
    df = df.dropna(subset=["Order_Amount"]).copy()
    df["Delivery_Min"] = df["Delivery_Min"].fillna(df["Delivery_Min"].median())
    df = df.drop_duplicates()
    # Remove outliers
    return df[(df["Delivery_Min"] <= 120) & (df["Order_Amount"] <= 10000)].copy()


if not DATA_PATH.exists():
    st.error(f"Data file not found. Put '{DATA_PATH.name}' in the same folder as app.py.")
    st.stop()

data = load_data(DATA_PATH)

# ---------- Sidebar filters ----------
st.sidebar.header("Filters")


def sidebar_filter(label, column):
    options = sorted(data[column].unique())
    return st.sidebar.multiselect(label, options, default=options)


cities = sidebar_filter("City", "City")
slots = sidebar_filter("Time slot", "Time_Slot")
statuses = sidebar_filter("Delivery status", "Status")

filtered = data[
    data["City"].isin(cities)
    & data["Time_Slot"].isin(slots)
    & data["Status"].isin(statuses)
]

# ---------- Header ----------
st.title("🛵 Food Delivery Dashboard")
st.write("Order, delivery time and revenue insights for the selected filters.")

if filtered.empty:
    st.warning("No orders match these filters. Select at least one option in each filter.")
    st.stop()

# ---------- Key metrics ----------
delivered = filtered[filtered["Status"] == "Delivered"]

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total orders", len(filtered), border=True)
c2.metric("Avg delivery time", f"{np.mean(filtered['Delivery_Min']):.1f} min", border=True)
c3.metric("Revenue (delivered)", f"PKR {np.sum(delivered['Order_Amount']):,.0f}", border=True)
c4.metric("Peak time slot", filtered["Time_Slot"].mode()[0], border=True)

slot_order = [s for s in SLOT_ORDER if s in filtered["Time_Slot"].unique()]


def show(fig):
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)


def new_chart(title):
    st.subheader(title)
    return plt.subplots(figsize=(7, 4.2))


# ---------- Charts ----------
tab1, tab2, tab3 = st.tabs(["Orders", "Delivery time", "Data"])

with tab1:
    left, right = st.columns(2)

    with left:
        fig, ax = new_chart("Order status by city")
        sns.countplot(data=filtered, x="City", hue="Status", palette=STATUS_COLORS, ax=ax)
        ax.set(xlabel="City", ylabel="Number of orders")
        show(fig)
        st.caption("Compares delivered and cancelled orders in each city.")

    with right:
        fig, ax = new_chart("Orders per time slot")
        sns.countplot(data=filtered, x="Time_Slot", hue="Status", order=slot_order,
                      palette=STATUS_COLORS, ax=ax)
        ax.set(xlabel="Time slot", ylabel="Number of orders")
        show(fig)
        st.caption("Shows which time of day receives the most orders.")

with tab2:
    left, right = st.columns(2)

    with left:
        fig, ax = new_chart("Delivery time distribution")
        sns.histplot(filtered["Delivery_Min"], bins=10, color=CORAL, edgecolor=NAVY, ax=ax)
        ax.set(xlabel="Delivery time (minutes)", ylabel="Number of orders")
        show(fig)
        st.caption("Shows how often each range of delivery time occurs.")

        fig, ax = new_chart("Average time by city and slot")
        sns.barplot(data=filtered, x="City", y="Delivery_Min", hue="Time_Slot",
                    hue_order=slot_order, palette=SLOT_COLORS, errorbar=None, ax=ax)
        ax.set(xlabel="City", ylabel="Average delivery time (minutes)")
        show(fig)
        st.caption("Compares average delivery time across cities and time slots.")

    with right:
        fig, ax = new_chart("Delivery time spread by city")
        sns.boxplot(data=filtered, x="City", y="Delivery_Min", hue="City",
                    palette=CITY_COLORS, legend=False, boxprops={"alpha": 0.8},
                    medianprops={"color": CREAM, "linewidth": 2}, ax=ax)
        ax.set(xlabel="City", ylabel="Delivery time (minutes)")
        show(fig)
        st.caption("The middle line of each box is the median delivery time.")

        fig, ax = new_chart("Order amount vs delivery time")
        sns.scatterplot(data=filtered, x="Order_Amount", y="Delivery_Min", hue="City",
                        palette=CITY_COLORS, s=60, alpha=0.85, ax=ax)
        ax.set(xlabel="Order amount (PKR)", ylabel="Delivery time (minutes)")
        show(fig)
        st.caption("Shows the relationship between order amount and delivery time.")

with tab3:
    st.subheader("Filtered orders")
    st.dataframe(filtered, hide_index=True)
    st.subheader("Summary by city and time slot")
    summary = filtered.groupby(["City", "Time_Slot"])[["Delivery_Min", "Order_Amount"]].mean().round(1)
    st.dataframe(summary)
