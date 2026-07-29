import pandas as pd
import streamlit as st
import plotly.graph_objects as go

st.set_page_config(layout="wide")

st.title("📊 MWWL Live Dashboard")

st.sidebar.header("Upload Data Files")

txt_file = st.sidebar.file_uploader("Upload TXT file (MWWL)", type=["txt"])
csv_file = st.sidebar.file_uploader("Upload CSV file (MWWL2 + DQAP)", type=["csv"])

if txt_file and csv_file:

    # ---- Load TXT ----
    txt = pd.read_csv(
        txt_file,
        header=None,
        names=["date", "time", "label", "value", "unit", "flag"],
    )

    txt["datetime"] = pd.to_datetime(
        txt["date"] + " " + txt["time"], format="%m/%d/%Y %H:%M:%S"
    )

    mwwl = txt.loc[txt["label"] == "MWWL", ["datetime", "value"]].rename(
        columns={"value": "MWWL"}
    )

    # ---- Load CSV ----
    csv = pd.read_csv(
        csv_file,
        header=None,
        skiprows=10,
        names=["date", "time", "label", "value", "unit", "flag"],
    )

    csv["datetime"] = pd.to_datetime(
        csv["date"] + " " + csv["time"], format="%m/%d/%Y %H:%M:%S"
    )

    mwwl2 = csv.loc[csv["label"] == "MWWL2", ["datetime", "value"]].rename(
        columns={"value": "MWWL2"}
    )

    dqap = csv.loc[csv["label"] == "DQAP1_360", ["datetime", "value"]].rename(
        columns={"value": "DQAP1_360"}
    )

    # ---- Resample ----
    mwwl_r = mwwl.set_index("datetime").resample("1min").mean()
    mwwl2_r = mwwl2.set_index("datetime").resample("1min").mean()
    dqap_r = dqap.set_index("datetime").resample("1min").mean()

    merged = (
        mwwl_r.join(mwwl2_r, how="outer")
        .join(dqap_r, how="outer")
        .sort_index()
    )

    # ---- Plot ----
    fig = go.Figure()

    fig.add_trace(
        go.Scattergl(
            x=merged.index,
            y=merged["MWWL"],
            mode="lines",
            name="MWWL",
        )
    )

    fig.add_trace(
        go.Scattergl(
            x=merged.index,
            y=merged["MWWL2"],
            mode="lines",
            name="MWWL2",
        )
    )

    fig.add_trace(
        go.Scattergl(
            x=merged.index,
            y=merged["DQAP1_360"],
            mode="lines",
            name="DQAP1_360",
        )
    )

    fig.update_layout(
        title="MWWL vs MWWL2 & DQAP1_360",
        xaxis_title="Time",
        yaxis_title="Water Level (m)",
        template="plotly_white",
    )

    st.plotly_chart(fig, use_container_width=True)

    st.success("✅ Data loaded and visualized!")

else:
    st.info("Upload both files to begin.")
