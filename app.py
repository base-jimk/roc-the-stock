import streamlit as st
import yfinance as yf
import altair as alt
import pandas as pd

# Runs at startup; configures browser tab title/image and page layout
st.set_page_config(
    page_title="RoC the Stock",
    page_icon=":chart_with_downwards_trend:",
    layout="wide"
)

# --- Top row: left title + right 'search bar' ---
top = st.container()
with top:
    left, right = st.columns([30,70],vertical_alignment="top")
# ----- Left portion: page title & description ----- #
    with left:
        st.markdown(
    "# :material/function: Stock Price Velocity\n" \
    "Plot stock prices and their rates of change for momentum analysis")
# ----- Right portion: search bar ----- #
    with right:
        stonk_ticker = st.text_input(
        label="ticker input",
        label_visibility="hidden",
        placeholder="Search stonk ticker and press Enter…",
        )
# ---- Divider between search and charts ----- #
st.divider()

# --- Update URL query parameters on user search text input --- #
if stonk_ticker:
    st.query_params["stock"] = stonk_ticker
else:
    # Clear the param if input is empty
    st.query_params.pop("stock", None)
    st.stop()

# --- Fetch the data and stash in the cache for 4 hrs before deletion --- #
@st.cache_data(show_spinner="Fetching Data...", ttl = "4h")
def get_data(stonk):
    y_ticker = yf.Tickers(stonk)
    data = y_ticker.history(period='1mo')
    if data is None:
        raise RuntimeError("YFinance returned no data.")
    return data["Close"]  # Grab daily closing price only

try:
    stock_data = get_data(stonk_ticker)
except yf.exceptions.YFRateLimitError as e:
    st.warning("YFinance is rate-limiting us :(\nTry again later.")
    get_data.clear()  # Remove the bad cache entry.
    st.stop()

empty_columns = stock_data.columns[stock_data.isna().all()].tolist()
if empty_columns:
    st.error(f"Error loading data for the tickers: {', '.join(empty_columns)}.")
    st.stop()


# --- Prepare Close Price data for altair plot --- #
plot_close_df = (
    stock_data.reset_index().melt(
        id_vars="Date",
        var_name="Stonk",
        value_name="Price",
    )
)

# --- Global chart behavior: Hover for Tooltips --- #
hover = alt.selection_point(
    fields=["Date"],
    nearest=True,
    on="mouseover",
    empty="none",
)
# --- Mid Container: Stock Price Chart --- #
mid = st.container()
with mid:
    price_chart = (
        alt.Chart(plot_close_df, title=f"{stonk_ticker.upper()} Price Chart (Daily Close)")
        .mark_line()
        .encode(
            x=alt.X("Date:T", title="Date"),
            y=alt.Y("Price:Q", title="Price ($USD)", scale=alt.Scale(zero=False)),
            tooltip=["Date:T", "Ticker:N", "Price:Q"],
        )
        .properties(height=400)
    )
    # Show data points on hover
    points = price_chart.transform_filter(hover).mark_circle(size=65)
    # Show tooltips and vertical ruler on hover
    tooltips = (
        alt.Chart(plot_close_df)
        .mark_rule(
            strokeWidth=2,
            color="aqua"
        )
        .encode(
            x="yearmonthdate(Date)",
            y="Price",
            opacity=alt.condition(hover, alt.value(0.6), alt.value(0)),
            tooltip=[
                alt.Tooltip("Date", title="Date"),
                alt.Tooltip("Price", title="Price (USD)"),
            ],
        )
    .add_params(hover)
    )
    # Compile chart data + hover points + hover tooltips
    data_layers = price_chart + points + tooltips
    # Plot that ish
    st.altair_chart(data_layers, width='stretch')

        
