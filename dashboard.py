import pandas as pd
import streamlit as st
import plotly.express as px

st.set_page_config(page_title="PCAP Traffic Dashboard", layout="wide")

st.title("📡 Network Traffic Visualization Dashboard")
st.caption("PCAP → tshark → CSV → Python Visualization (60 sec capture)")

# ---- Load data ----
@st.cache_data
def load_data(path):
    df = pd.read_csv(path)
    df.columns = df.columns.str.strip()

    df["time"] = pd.to_datetime(df["frame.time_epoch"], unit="s", errors="coerce")
    df["protocol"] = df["_ws.col.protocol"].astype(str).str.strip()
    
    # seconds since capture start
    t0 = df["time"].min()
    df["t_sec"] = (df["time"] - t0).dt.total_seconds()


    df["src_port"] = df["tcp.srcport"].fillna(df["udp.srcport"])
    df["dst_port"] = df["tcp.dstport"].fillna(df["udp.dstport"])

    df["src_port"] = pd.to_numeric(df["src_port"], errors="coerce")
    df["dst_port"] = pd.to_numeric(df["dst_port"], errors="coerce")
    df["frame.len"] = pd.to_numeric(df["frame.len"], errors="coerce")

    df = df.dropna(subset=["ip.src", "ip.dst", "time"])
    return df


uploaded = st.file_uploader("Upload traffic.csv", type=["csv"])

if uploaded:
    df = load_data(uploaded)
else:
    df = load_data("traffic.csv")

# ---- Sidebar filters ----
st.sidebar.header("Filters")


protocols = sorted(df["protocol"].dropna().unique())
selected_protocols = st.sidebar.multiselect("Protocol", protocols, default=protocols)

df_f = df[df["protocol"].isin(selected_protocols)]

min_t, max_t = df_f["time"].min(), df_f["time"].max()
# time_range = st.sidebar.slider(
#     "Time range",
#     min_value=min_t.to_pydatetime(),
#     max_value=max_t.to_pydatetime(),
#     value=(min_t.to_pydatetime(), max_t.to_pydatetime()),
# )
# df_f = df_f[(df_f["time"] >= time_range[0]) & (df_f["time"] <= time_range[1])]

st.sidebar.subheader("Time Filter (seconds since start)")

min_s = float(df_f["t_sec"].min())
max_s = float(df_f["t_sec"].max())

start_s, end_s = st.sidebar.slider(
    "Capture window (sec)",
    min_value=0.0,
    max_value=max_s,
    value=(0.0, max_s),
    step=1.0
)

df_f = df_f[(df_f["t_sec"] >= start_s) & (df_f["t_sec"] <= end_s)]
st.sidebar.caption(f"Capture start: {df['time'].min()}")
st.sidebar.caption(f"Capture end: {df['time'].max()}")


src_ips = sorted(df["ip.src"].unique())
selected_src = st.sidebar.multiselect("Source IP", src_ips)

if selected_src:
    df_f = df_f[df_f["ip.src"].isin(selected_src)]

ports = sorted(df["dst_port"].dropna().astype(int).unique())
selected_ports = st.sidebar.multiselect("Destination Port", ports)

if selected_ports:
    df_f = df_f[df_f["dst_port"].isin(selected_ports)]

# ---- KPIs ----
col1, col2, col3, col4 = st.columns(4)
col1.metric("Packets", len(df_f))
col2.metric("Unique Source IPs", df_f["ip.src"].nunique())
col3.metric("Unique Destination IPs", df_f["ip.dst"].nunique())
col4.metric("Total Bytes", int(df_f["frame.len"].sum()))

st.divider()

# ---- Charts Row 1 ----
c1, c2 = st.columns(2)

with c1:
    proto_counts = df_f["protocol"].value_counts().head(10).reset_index()
    proto_counts.columns = ["protocol", "count"]
    fig = px.bar(proto_counts, x="protocol", y="count", title="Top Protocols")
    st.plotly_chart(fig, use_container_width=True)

with c2:
    # pps = df_f.set_index("time").resample("1S").size().reset_index(name="packets")
    # fig = px.line(pps, x="time", y="packets", title="Packets per Second")
    # st.plotly_chart(fig, use_container_width=True)
    pps = (
    df_f.assign(sec=df_f["t_sec"].astype(int))
       .groupby("sec")
       .size()
       .reset_index(name="packets")
)

fig = px.line(pps, x="sec", y="packets", title="Packets per Second (PPS)")
st.plotly_chart(fig, use_container_width=True)


# ---- Charts Row 2 ----
c3, c4 = st.columns(2)

with c3:
    top_src = df_f["ip.src"].value_counts().head(10).reset_index()
    top_src.columns = ["src_ip", "count"]
    fig = px.bar(top_src, x="src_ip", y="count", title="Top Source IPs (Talkers)")
    st.plotly_chart(fig, use_container_width=True)

with c4:
    top_ports = df_f["dst_port"].dropna().astype(int).value_counts().head(10).reset_index()
    top_ports.columns = ["dst_port", "count"]
    fig = px.bar(top_ports, x="dst_port", y="count", title="Top Destination Ports")
    st.plotly_chart(fig, use_container_width=True)

# ---- Tables ----
st.divider()
t1, t2 = st.columns(2)

with t1:
    st.subheader("Top Destination IPs")
    st.dataframe(df_f["ip.dst"].value_counts().head(15).reset_index(name="count"))

with t2:
    st.subheader("Sample Packets")
    st.dataframe(df_f[["time","ip.src","ip.dst","protocol","src_port","dst_port","frame.len"]].head(20))
