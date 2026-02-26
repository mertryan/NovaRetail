import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(layout=“wide”)
st.title(“NovaRetail Customer Intelligence Dashboard”)
st.markdown(”**Interactive Revenue, Segment & Behavior Analysis**”)

# STEP 3 — Load Data

REQUIRED_FIELDS = [
“label”, “customerid”, “transactionid”, “transactiondate”,
“productcategory”, “purchaseamount”, “customeragegroup”,
“customergender”, “customerregion”, “customersatisfaction”, “retailchannel”
]

try:
df = pd.read_excel(“NR_dataset.xlsx”)
except FileNotFoundError:
st.error(“Dataset file not found in repository.”)
st.stop()
except Exception as e:
st.error(f”Error loading dataset: {e}”)
st.stop()

# Normalize column names

df.columns = [c.strip().lower().replace(” “, “_”) for c in df.columns]

# Validate required fields

missing = [f for f in REQUIRED_FIELDS if f not in df.columns]
if missing:
st.error(f”Missing required columns: {missing}”)
st.write(df.columns)
st.stop()

# Convert types

df[“purchaseamount”] = pd.to_numeric(df[“purchaseamount”], errors=“coerce”)
df = df.dropna(subset=[“purchaseamount”])

df[“transactiondate”] = pd.to_datetime(df[“transactiondate”], errors=“coerce”)
df = df.dropna(subset=[“transactiondate”])

df[“year_month”] = df[“transactiondate”].dt.to_period(“M”)

# STEP 4 — Sidebar Filters

st.sidebar.header(“Filters”)

def make_filter(label, col):
options = [“All”] + sorted(df[col].dropna().unique().tolist(), key=str)
return st.sidebar.multiselect(label, options=options, default=[“All”])

seg_filter = make_filter(“Segment”, “label”)
region_filter = make_filter(“Region”, “customerregion”)
cat_filter = make_filter(“Product Category”, “productcategory”)
channel_filter = make_filter(“Retail Channel”, “retailchannel”)
age_filter = make_filter(“Age Group”, “customeragegroup”)

# STEP 5 — Filtering Logic

filtered_df = df.copy()

if “All” not in seg_filter:
filtered_df = filtered_df[filtered_df[“label”].isin(seg_filter)]
if “All” not in region_filter:
filtered_df = filtered_df[filtered_df[“customerregion”].isin(region_filter)]
if “All” not in cat_filter:
filtered_df = filtered_df[filtered_df[“productcategory”].isin(cat_filter)]
if “All” not in channel_filter:
filtered_df = filtered_df[filtered_df[“retailchannel”].isin(channel_filter)]
if “All” not in age_filter:
filtered_df = filtered_df[filtered_df[“customeragegroup”].isin(age_filter)]

if filtered_df.empty:
st.warning(“No data matches the selected filters.”)
st.stop()

# STEP 6 — KPI Cards

col1, col2, col3, col4 = st.columns(4)
col1.metric(“Total Revenue”, f”${filtered_df[‘purchaseamount’].sum():,.2f}”)
col2.metric(“Avg Purchase Amount”, f”${filtered_df[‘purchaseamount’].mean():,.2f}”)
col3.metric(“Avg Satisfaction Score”, f”{filtered_df[‘customersatisfaction’].mean():.2f}”)
col4.metric(“Unique Customers”, filtered_df[“customerid”].nunique())

st.markdown(”—”)

# STEP 7 — Charts

# Chart 1 — Revenue by Segment and Channel

rev_seg_ch = (
filtered_df.groupby([“label”, “retailchannel”], as_index=False)[“purchaseamount”].sum()
)
fig1 = px.bar(
rev_seg_ch, x=“label”, y=“purchaseamount”, color=“retailchannel”,
title=“Total Revenue by Customer Segment and Retail Channel”,
template=“plotly_white”, barmode=“group”,
labels={“purchaseamount”: “Total Revenue”, “label”: “Segment”, “retailchannel”: “Retail Channel”}
)
fig1.update_layout(legend_title_text=“Retail Channel”)

# Chart 2 — Segment Distribution (Pie)

seg_dist = filtered_df.groupby(“label”, as_index=False)[“customerid”].count()
fig2 = px.pie(
seg_dist, values=“customerid”, names=“label”,
title=“Customer Distribution by Segment”,
template=“plotly_white”
)

# Chart 3 — Revenue by Product Category

rev_cat = (
filtered_df.groupby([“productcategory”, “label”], as_index=False)[“purchaseamount”].sum()
)
fig3 = px.bar(
rev_cat, x=“productcategory”, y=“purchaseamount”, color=“label”,
title=“Total Revenue by Product Category and Segment”,
template=“plotly_white”, barmode=“stack”,
labels={“purchaseamount”: “Total Revenue”, “productcategory”: “Product Category”, “label”: “Segment”}
)
fig3.update_layout(legend_title_text=“Segment”)

# Chart 4 — Revenue Trend Over Time

rev_trend = (
filtered_df.groupby([“year_month”, “label”], as_index=False)[“purchaseamount”].sum()
)
rev_trend[“year_month”] = rev_trend[“year_month”].astype(str)
rev_trend = rev_trend.sort_values(“year_month”)
fig4 = px.line(
rev_trend, x=“year_month”, y=“purchaseamount”, color=“label”,
title=“Monthly Revenue Trend by Segment”,
template=“plotly_white”,
labels={“purchaseamount”: “Total Revenue”, “year_month”: “Month”, “label”: “Segment”}
)
fig4.update_layout(legend_title_text=“Segment”)

# Chart 5 — Avg Satisfaction by Segment

avg_sat = filtered_df.groupby(“label”, as_index=False)[“customersatisfaction”].mean()
fig5 = px.bar(
avg_sat, x=“label”, y=“customersatisfaction”, color=“label”,
title=“Average Customer Satisfaction by Segment”,
template=“plotly_white”,
labels={“customersatisfaction”: “Avg Satisfaction”, “label”: “Segment”}
)
fig5.update_layout(showlegend=False, yaxis=dict(range=[1, 5]))

# Display Charts

c1, c2 = st.columns(2)
with c1:
st.plotly_chart(fig1, use_container_width=True)
with c2:
st.plotly_chart(fig2, use_container_width=True)

c3, c4 = st.columns(2)
with c3:
st.plotly_chart(fig3, use_container_width=True)
with c4:
st.plotly_chart(fig4, use_container_width=True)

st.plotly_chart(fig5, use_container_width=True)

# STEP 8 — Filtered Data Table

st.markdown(”### Filtered Transaction Data”)
display_cols = [
“transactionid”, “transactiondate”, “label”, “productcategory”,
“purchaseamount”, “customerregion”, “retailchannel”,
“customersatisfaction”, “customeragegroup”, “customergender”
]
display_cols = [c for c in display_cols if c in filtered_df.columns]
st.dataframe(filtered_df[display_cols].reset_index(drop=True), use_container_width=True)
