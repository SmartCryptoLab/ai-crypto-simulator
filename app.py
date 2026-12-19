
import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go

st.set_page_config(
    page_title="My AI Crypto Simulator",
    page_icon="📊",
    layout="wide"
)

st.title("📊 My AI Crypto Simulator")
st.caption("Educational crypto market analysis — paper trading only.")

# Choose cryptocurrency
coin = st.selectbox(
    "Choose a cryptocurrency",
    ["Bitcoin (BTC-USD)", "Ethereum (ETH-USD)"]
)

period = st.selectbox(
    "Choose history period",
    ["1mo", "3mo", "6mo", "1y"],
    index=1
)

symbol = coin.split("(")[1].replace(")", "")

@st.cache_data(ttl=300)
def get_data(ticker, selected_period):
    data = yf.Ticker(ticker).history(
        period=selected_period,
        interval="1d",
        auto_adjust=True
    )
    return data

try:

    df = get_data(symbol, period)


    if df.empty or len(df) < 20:
        st.error("Not enough market data. Please try another period.")
        st.stop()

    df["MA_7"] = df["Close"].rolling(7).mean()
    df["MA_20"] = df["Close"].rolling(20).mean()

    change = df["Close"].diff()
    gains = change.clip(lower=0)
    losses = -change.clip(upper=0)

    avg_gain = gains.rolling(14).mean()
    avg_loss = losses.rolling(14).mean()

    rs = avg_gain / avg_loss.replace(0, float("nan"))
    df["RSI"] = 100 - (100 / (1 + rs))
    df["RSI"] = df["RSI"].fillna(50)

    latest_price = float(df["Close"].iloc[-1])
    latest_rsi = float(df["RSI"].iloc[-1])
    ma7 = float(df["MA_7"].iloc[-1])
    ma20 = float(df["MA_20"].iloc[-1])

    st.subheader("Market Overview")

    col1, col2, col3 = st.columns(3)
    col1.metric("Latest Price", f"${latest_price:,.2f}")
    col2.metric("RSI", f"{latest_rsi:.2f}")
    col3.metric("7-day Moving Average", f"${ma7:,.2f}")

    # Educational signal
    if ma7 > ma20 and latest_rsi < 70:
        signal = "BUY condition"
    elif ma7 < ma20 and latest_rsi > 30:
        signal = "SELL condition"
    else:
        signal = "HOLD condition"

    st.subheader("Rule-Based Analysis")
    st.info(f"Current indicator condition: **{signal}**")
    st.caption(
        "This is a simple educational rule, not a prediction or "
        "a recommendation to buy or sell."
    )

    # Price chart
    st.subheader("Price Chart")

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df.index, y=df["Close"],
        name="Price"
    ))
    fig.add_trace(go.Scatter(
        x=df.index, y=df["MA_7"],
        name="MA 7"
    ))
    fig.add_trace(go.Scatter(
        x=df.index, y=df["MA_20"],
        name="MA 20"
    ))

    fig.update_layout(
        template="plotly_dark",
        height=500,
        xaxis_title="Date",
        yaxis_title="Price (USD)"
    )

    st.plotly_chart(fig, use_container_width=True)

    # RSI chart
    st.subheader("Relative Strength Index")

    rsi_fig = go.Figure()
    rsi_fig.add_trace(go.Scatter(
        x=df.index, y=df["RSI"],
        name="RSI"
    ))
    rsi_fig.add_hline(y=70, line_dash="dash")
    rsi_fig.add_hline(y=30, line_dash="dash")
    rsi_fig.update_layout(
        template="plotly_dark",
        height=300,
        yaxis=dict(range=[0, 100])
    )

    st.plotly_chart(rsi_fig, use_container_width=True)

    st.caption(
        "Market data is supplied by Yahoo Finance and may be delayed "
        "or unavailable. This simulator does not place real trades."
    )

except Exception as error:
    st.error("Could not load market data. Please try again later.")
    st.caption(str(error))


# VIRTUAL TRADING PORTFOLIO
st.divider()
st.header("💰 Virtual Trading Portfolio")

if "cash" not in st.session_state:
    st.session_state.cash = 1000.0

if "btc" not in st.session_state:
    st.session_state.btc = 0.0

if "transactions" not in st.session_state:
    st.session_state.transactions = []

st.write("Starting virtual balance: $1,000")

col1, col2 = st.columns(2)

with col1:
    st.metric("Available Virtual Cash", f"${st.session_state.cash:,.2f}")

with col2:
    btc_value = st.session_state.btc * latest_price
    st.metric("Bitcoin Holdings", f"${btc_value:,.2f}")

st.metric(
    "Total Portfolio Value",
    f"${st.session_state.cash + btc_value:,.2f}"
)

st.subheader("Simulated Transactions")

amount = st.number_input(
    "Amount in USD",
    min_value=1.0,
    max_value=1000.0,
    value=50.0,
    step=10.0
)

buy_col, sell_col = st.columns(2)

with buy_col:
    if st.button("Buy Bitcoin"):
        if amount <= st.session_state.cash:
            st.session_state.btc += amount / latest_price
            st.session_state.cash -= amount     
            st.session_state.transactions.append({
    "Type": "BUY",
    "Date": str(pd.Timestamp.now()),
    "Price": latest_price,
    "Amount (USD)": amount,
    "BTC": amount / latest_price
})

            st.success("Simulated Bitcoin purchase completed!")
            st.rerun()
        else:
            st.error("Not enough virtual cash.")

with sell_col:
    if st.button("Sell Bitcoin"):
        btc_to_sell = amount / latest_price
        if btc_to_sell <= st.session_state.btc:
            st.session_state.btc -= btc_to_sell
            st.session_state.cash += amount
            st.session_state.transactions.append({
    "Type": "SELL",
    "Date": str(pd.Timestamp.now()),
    "Price": latest_price,
    "Amount (USD)": amount,
    "BTC": btc_to_sell
})

            st.success("Simulated Bitcoin sale completed!")
            st.rerun()
        else:
            st.error("Not enough virtual Bitcoin.")

st.caption(
    "Educational simulation only. No real money or cryptocurrency is involved."
)

st.divider()
st.subheader("📜 Transaction History")

if st.session_state.transactions:
    history = pd.DataFrame(st.session_state.transactions)
    st.dataframe(history, use_container_width=True)
else:
    st.info("No transactions yet. Try a simulated purchase!")
    
st.divider()
st.header("📈 Profit & Loss Tracker")

# Calculate remaining investment cost and realized profit/loss
remaining_cost = 0.0
realized_pnl = 0.0
total_bought = 0.0

for trade in st.session_state.transactions:
    trade_amount = float(trade["Amount (USD)"])
    trade_btc = float(trade["BTC"])

    if trade["Type"] == "BUY":
        remaining_cost += trade_amount
        total_bought += trade_amount

    elif trade["Type"] == "SELL" and st.session_state.btc > 0:
        average_cost = remaining_cost / (
            st.session_state.btc + trade_btc
        ) if st.session_state.btc + trade_btc > 0 else 0

        cost_of_sold_btc = average_cost * trade_btc
        remaining_cost -= cost_of_sold_btc
        realized_pnl += trade_amount - cost_of_sold_btc

current_btc_value = st.session_state.btc * latest_price
unrealized_pnl = current_btc_value - remaining_cost
total_pnl = realized_pnl + unrealized_pnl

col1, col2 = st.columns(2)

col1.metric("Total Invested", f"${remaining_cost:,.2f}")
col2.metric("Current BTC Value", f"${current_btc_value:,.2f}")

col3, col4 = st.columns(2)

col3.metric("Realized Profit/Loss", f"${realized_pnl:,.2f}")
col4.metric(
    "Unrealized Profit/Loss",
    f"${unrealized_pnl:,.2f}"
)

st.metric("Total Profit/Loss", f"${total_pnl:,.2f}")

st.caption(
    "Educational estimates based on recorded simulated transactions. "
    "Fees and other costs are not included."
)
    
st.divider()
st.header("🤖 AI Market Analysis")

# Analyze moving averages
if ma7 > ma20:
    trend = "Bullish"
    trend_explanation = "The 7-day average is above the 20-day average."
elif ma7 < ma20:
    trend = "Bearish"
    trend_explanation = "The 7-day average is below the 20-day average."
else:
    trend = "Neutral"
    trend_explanation = "The moving averages are equal."

# Analyze RSI
if latest_rsi >= 70:
    momentum = "High"
    rsi_explanation = "RSI is above or at 70, indicating strong recent upward momentum."
elif latest_rsi <= 30:
    momentum = "Low"
    rsi_explanation = "RSI is below or at 30, indicating weak recent momentum."
else:
    momentum = "Moderate"
    rsi_explanation = "RSI is between 30 and 70."

st.subheader("Market Summary")

col1, col2 = st.columns(2)
col1.metric("Trend", trend)
col2.metric("RSI Momentum", momentum)

st.write("**Moving Average Analysis:**")
st.write(trend_explanation)

st.write("**RSI Analysis:**")
st.write(rsi_explanation)

st.subheader("Overall Interpretation")

if trend == "Bullish" and momentum != "High":
    st.success("The indicators show a bullish trend with no high-RSI warning.")
elif trend == "Bearish" and momentum != "Low":
    st.warning("The indicators show a bearish trend.")
else:
    st.info("The indicators show mixed or potentially extreme conditions.")

st.caption(
    "Educational indicator analysis only. This is not a reliable prediction "
    "of future prices or a recommendation to trade."
)
st.divider()
st.header("📊 Portfolio Performance")

portfolio_value = (
    st.session_state.cash
    + (st.session_state.btc * latest_price)
)

st.metric(
    "Current Portfolio Value",
    f"${portfolio_value:,.2f}"
)

st.caption(
    "Your current virtual portfolio value. "
    "This is an educational simulation."
)



