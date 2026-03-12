
import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Global Conflict Market Monitor", layout="wide")

st.title("🌍 Global Conflict Market Monitor")

tickers = {
    "Gold": "GC=F",
    "Crude Oil": "CL=F",
    "Nifty 50": "^NSEI",
    "S&P 500": "^GSPC",
    "VIX": "^VIX"
}

data = {}

# Download data safely
for name, ticker in tickers.items():
    df = yf.download(ticker, period="3mo", interval="1d", progress=False)

    if df.empty:
        st.warning(f"No data available for {name}")
        continue

    df = df.reset_index()

    df["Daily Change %"] = df["Close"].pct_change() * 100
    df["Weekly Change %"] = df["Close"].pct_change(5) * 100

    data[name] = df

st.subheader("Market Snapshot")

cols = st.columns(len(data))

for i, (name, df) in enumerate(data.items()):

    latest = df.iloc[-1]

    price = float(latest["Close"])
    daily = float(latest["Daily Change %"]) if pd.notna(latest["Daily Change %"]) else 0

    cols[i].metric(
        label=name,
        value=f"{price:.2f}",
        delta=f"{daily:.2f}%"
    )

st.divider()

st.subheader("Market Trends")

for name, df in data.items():

    fig = px.line(
        df,
        x="Date",
        y="Close",
        title=name
    )

    st.plotly_chart(fig, use_container_width=True)

st.divider()

st.subheader("Conflict Risk Signal")

try:
    gold = float(data["Gold"]["Daily Change %"].iloc[-1])
    sp = float(data["S&P 500"]["Daily Change %"].iloc[-1])
    vix = float(data["VIX"]["Daily Change %"].iloc[-1])

    risk_score = gold + vix - sp

    st.metric("Risk Score", f"{risk_score:.2f}")

    if gold > 0 and sp < 0 and vix > 0:
        st.error("⚠️ RISK-OFF ENVIRONMENT DETECTED")
    else:
        st.success("Markets relatively stable")

except Exception:
    st.warning("Risk signal unavailable due to missing data")

st.divider()

st.subheader("Market Correlation")

prices = pd.DataFrame()

for name, df in data.items():
    prices[name] = df["Close"]

if not prices.empty:
    corr = prices.corr()

    fig = px.imshow(
        corr,
        text_auto=True,
        title="Asset Correlation"
    )

    st.plotly_chart(fig, use_container_width=True)
