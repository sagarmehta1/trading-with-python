"""
Moment Bond Screener
A bond screening and trading platform built on the Moment API.
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime

import moment_api
import utils

# ---------------------------------------------------------------------------
# Page Configuration
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Moment Bond Screener",
    page_icon="M",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS for professional financial terminal look
st.markdown("""
<style>
    /* Tighter layout */
    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 1rem;
    }

    /* Header styling */
    .main-header {
        font-size: 1.8rem;
        font-weight: 700;
        color: #E0E0E0;
        margin-bottom: 0;
        letter-spacing: -0.5px;
    }
    .sub-header {
        font-size: 0.9rem;
        color: #808080;
        margin-top: -0.5rem;
        margin-bottom: 1.5rem;
    }

    /* Metric cards */
    [data-testid="stMetric"] {
        background-color: #1A1F2B;
        border: 1px solid #2A3040;
        border-radius: 8px;
        padding: 12px 16px;
    }
    [data-testid="stMetricLabel"] {
        font-size: 0.75rem;
        color: #808080;
    }

    /* Table styling */
    .stDataFrame {
        border-radius: 8px;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: #0E1117;
        border-right: 1px solid #1A1F2B;
    }

    /* Section dividers */
    .section-header {
        font-size: 1.1rem;
        font-weight: 600;
        color: #C0C0C0;
        border-bottom: 1px solid #2A3040;
        padding-bottom: 0.5rem;
        margin-top: 1.5rem;
        margin-bottom: 1rem;
    }

    /* Status badges */
    .status-filled { color: #00C853; font-weight: 600; }
    .status-pending { color: #FFB300; font-weight: 600; }
    .status-rejected { color: #FF5252; font-weight: 600; }

    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}

    /* Detail card */
    .detail-card {
        background-color: #1A1F2B;
        border: 1px solid #2A3040;
        border-radius: 8px;
        padding: 1rem;
        margin-bottom: 0.5rem;
    }
    .detail-label {
        font-size: 0.75rem;
        color: #808080;
        margin-bottom: 0.1rem;
    }
    .detail-value {
        font-size: 0.95rem;
        color: #E0E0E0;
        font-weight: 500;
        margin-bottom: 0.5rem;
    }
</style>
""", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# API Key
# ---------------------------------------------------------------------------
def get_api_key() -> str:
    """Get the API key from Streamlit secrets."""
    try:
        return st.secrets["MOMENT_API_KEY"]
    except Exception:
        return ""


# ---------------------------------------------------------------------------
# Cached Data Loading
# ---------------------------------------------------------------------------
@st.cache_data(ttl=3600, show_spinner="Loading bond reference data...")
def load_instruments(api_key: str) -> pd.DataFrame:
    """Load and cache the instruments reference data."""
    df = moment_api.fetch_instruments(api_key)
    return df


@st.cache_data(ttl=300, show_spinner="Loading market data...")
def load_inventory(api_key: str, isins_tuple: tuple) -> pd.DataFrame:
    """Load and cache inventory (bid/ask) data for given ISINs."""
    isins = list(isins_tuple)
    if not isins:
        return pd.DataFrame()
    data = moment_api.fetch_inventory_batch(api_key, isins)
    return moment_api.parse_inventory_to_df(data)


@st.cache_data(ttl=300, show_spinner="Loading price history...")
def load_price_history(api_key: str, isin: str, days: int) -> pd.DataFrame:
    """Load and cache price history for a bond."""
    return moment_api.fetch_price_history(api_key, isin, days)


# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.markdown('<p class="main-header">Moment Bond Screener</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Fixed Income Screening & Trading Platform | Paper Environment</p>', unsafe_allow_html=True)

api_key = get_api_key()
if not api_key:
    st.error("API key not configured. Please add MOMENT_API_KEY to your Streamlit secrets.")
    st.stop()

# ---------------------------------------------------------------------------
# Load Data
# ---------------------------------------------------------------------------
try:
    instruments_df = load_instruments(api_key)
except Exception as e:
    st.error(f"Failed to load bond data: {e}")
    st.stop()

# Identify key columns (handle varying column names from CSV)
col_map = {}
for col in instruments_df.columns:
    cl = col.lower()
    if "isin" in cl and "isin" not in col_map:
        col_map["isin"] = col
    elif "cusip" in cl and "cusip" not in col_map:
        col_map["cusip"] = col
    elif "issuer" in cl and "name" in cl and "issuer_name" not in col_map:
        col_map["issuer_name"] = col
    elif cl == "issuer" and "issuer_name" not in col_map:
        col_map["issuer_name"] = col
    elif "description" in cl and "description" not in col_map:
        col_map["description"] = col
    elif "coupon" in cl and "type" not in cl and "freq" not in cl and "coupon" not in col_map:
        col_map["coupon"] = col
    elif "maturity" in cl and "date" in cl and "maturity_date" not in col_map:
        col_map["maturity_date"] = col
    elif cl == "maturity" and "maturity_date" not in col_map:
        col_map["maturity_date"] = col
    elif "sector" in cl and "sector" not in col_map:
        col_map["sector"] = col
    elif "rating" in cl and "sp" in cl.replace("&", "").replace("_", "") and "sp_rating" not in col_map:
        col_map["sp_rating"] = col
    elif "rating" in cl and "sp_rating" not in col_map:
        col_map["sp_rating"] = col
    elif "type" in cl and "security" in cl and "security_type" not in col_map:
        col_map["security_type"] = col
    elif cl == "type" and "security_type" not in col_map:
        col_map["security_type"] = col
    elif "status" in cl and "status" not in col_map:
        col_map["status"] = col
    elif "coupon_type" in cl and "coupon_type" not in col_map:
        col_map["coupon_type"] = col
    elif "coupon_freq" in cl or "coupon_frequency" in cl and "coupon_frequency" not in col_map:
        col_map["coupon_frequency"] = col
    elif "issue_date" in cl and "issue_date" not in col_map:
        col_map["issue_date"] = col
    elif "country" in cl and "country" not in col_map:
        col_map["country"] = col
    elif "currency" in cl and "currency" not in col_map:
        col_map["currency"] = col
    elif "par" in cl and "value" in cl and "par_value" not in col_map:
        col_map["par_value"] = col
    elif "callable" in cl and "callable" not in col_map:
        col_map["callable"] = col
    elif "issue_size" in cl or "amount_outstanding" in cl and "issue_size" not in col_map:
        col_map["issue_size"] = col
    elif "ticker" in cl and "ticker" not in col_map:
        col_map["ticker"] = col


def get_col(key: str, default=""):
    """Get values from a mapped column, or return default."""
    if key in col_map:
        return instruments_df[col_map[key]]
    return pd.Series([default] * len(instruments_df), index=instruments_df.index)


# Add maturity year for filtering
if "maturity_date" in col_map:
    try:
        instruments_df["_maturity_dt"] = pd.to_datetime(get_col("maturity_date"), errors="coerce")
        instruments_df["_maturity_year"] = instruments_df["_maturity_dt"].dt.year
    except Exception:
        instruments_df["_maturity_year"] = None
else:
    instruments_df["_maturity_year"] = None

# Add numeric coupon for filtering
if "coupon" in col_map:
    instruments_df["_coupon_num"] = pd.to_numeric(get_col("coupon"), errors="coerce")
else:
    instruments_df["_coupon_num"] = None


# ---------------------------------------------------------------------------
# Section A: Filters (Sidebar)
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### Filters")

    # Free text search
    search_text = st.text_input(
        "Search",
        placeholder="ISIN, CUSIP, issuer, or description...",
        help="Search across ISIN, CUSIP, issuer name, and description"
    )

    # Sector filter
    if "sector" in col_map:
        sectors = sorted(get_col("sector").dropna().unique().tolist())
        selected_sectors = st.multiselect("Sector", sectors, help="Filter by bond sector")
    else:
        selected_sectors = []

    # Bond type filter
    if "security_type" in col_map:
        types = sorted(get_col("security_type").dropna().unique().tolist())
        selected_types = st.multiselect("Bond Type", types, help="Filter by security type")
    else:
        selected_types = []

    # S&P Rating filter
    if "sp_rating" in col_map:
        ratings = sorted(
            [r for r in get_col("sp_rating").dropna().unique().tolist() if r],
            key=utils.rating_sort_key
        )
        if ratings:
            selected_ratings = st.multiselect("S&P Rating", ratings, help="Filter by credit rating")
        else:
            selected_ratings = []
    else:
        selected_ratings = []

    # Maturity range
    valid_years = instruments_df["_maturity_year"].dropna()
    if len(valid_years) > 0:
        min_year = int(valid_years.min())
        max_year = int(valid_years.max())
        if min_year < max_year:
            maturity_range = st.slider(
                "Maturity Year Range",
                min_value=min_year,
                max_value=max_year,
                value=(min_year, max_year),
                help="Filter by maturity year"
            )
        else:
            maturity_range = (min_year, max_year)
    else:
        maturity_range = None

    # Coupon range
    valid_coupons = instruments_df["_coupon_num"].dropna()
    if len(valid_coupons) > 0:
        min_coupon = float(valid_coupons.min())
        max_coupon = float(valid_coupons.max())
        if min_coupon < max_coupon:
            coupon_range = st.slider(
                "Coupon Range (%)",
                min_value=min_coupon,
                max_value=max_coupon,
                value=(min_coupon, max_coupon),
                step=0.25,
                help="Filter by coupon rate"
            )
        else:
            coupon_range = (min_coupon, max_coupon)
    else:
        coupon_range = None

    st.markdown("---")
    st.markdown(
        '<p style="font-size: 0.75rem; color: #606060;">Paper trading environment. '
        'Data is simulated and for demonstration purposes only.</p>',
        unsafe_allow_html=True
    )

# ---------------------------------------------------------------------------
# Apply Filters
# ---------------------------------------------------------------------------
filtered_df = instruments_df.copy()

# Text search
if search_text:
    search_lower = search_text.lower()
    mask = pd.Series([False] * len(filtered_df), index=filtered_df.index)
    for key in ["isin", "cusip", "issuer_name", "description", "ticker"]:
        if key in col_map:
            mask = mask | get_col(key).astype(str).str.lower().str.contains(search_lower, na=False)
    filtered_df = filtered_df[mask]

# Sector
if selected_sectors and "sector" in col_map:
    filtered_df = filtered_df[filtered_df[col_map["sector"]].isin(selected_sectors)]

# Bond type
if selected_types and "security_type" in col_map:
    filtered_df = filtered_df[filtered_df[col_map["security_type"]].isin(selected_types)]

# Rating
if selected_ratings and "sp_rating" in col_map:
    filtered_df = filtered_df[filtered_df[col_map["sp_rating"]].isin(selected_ratings)]

# Maturity range
if maturity_range:
    filtered_df = filtered_df[
        (filtered_df["_maturity_year"].isna()) |
        ((filtered_df["_maturity_year"] >= maturity_range[0]) &
         (filtered_df["_maturity_year"] <= maturity_range[1]))
    ]

# Coupon range
if coupon_range:
    filtered_df = filtered_df[
        (filtered_df["_coupon_num"].isna()) |
        ((filtered_df["_coupon_num"] >= coupon_range[0]) &
         (filtered_df["_coupon_num"] <= coupon_range[1]))
    ]

# ---------------------------------------------------------------------------
# Section B: Bonds Table
# ---------------------------------------------------------------------------
st.markdown(f'<p class="section-header">Bond Inventory ({len(filtered_df)} bonds)</p>', unsafe_allow_html=True)

# Load inventory data for filtered bonds
inventory_df = pd.DataFrame()
if len(filtered_df) > 0 and "isin" in col_map:
    isins = filtered_df[col_map["isin"]].dropna().tolist()
    if isins:
        try:
            inventory_df = load_inventory(api_key, tuple(isins))
        except Exception as e:
            st.warning(f"Could not load market data: {e}")

# Build display table
display_cols = []
col_config = {}

if "isin" in col_map:
    display_cols.append(("ISIN", col_map["isin"]))
if "cusip" in col_map:
    display_cols.append(("CUSIP", col_map["cusip"]))
if "issuer_name" in col_map:
    display_cols.append(("Issuer", col_map["issuer_name"]))
elif "description" in col_map:
    display_cols.append(("Description", col_map["description"]))
if "coupon" in col_map:
    display_cols.append(("Coupon", col_map["coupon"]))
if "maturity_date" in col_map:
    display_cols.append(("Maturity", col_map["maturity_date"]))
if "sp_rating" in col_map:
    display_cols.append(("Rating", col_map["sp_rating"]))
if "sector" in col_map:
    display_cols.append(("Sector", col_map["sector"]))
if "security_type" in col_map:
    display_cols.append(("Type", col_map["security_type"]))

# Create display DataFrame
if display_cols:
    display_df = filtered_df[[c[1] for c in display_cols]].copy()
    display_df.columns = [c[0] for c in display_cols]
else:
    display_df = filtered_df.copy()

# Merge market data
if not inventory_df.empty and "ISIN" in display_df.columns:
    display_df = display_df.merge(
        inventory_df[["isin", "best_bid", "best_ask"]].rename(
            columns={"isin": "ISIN", "best_bid": "Bid", "best_ask": "Ask"}
        ),
        on="ISIN",
        how="left"
    )

display_df = display_df.reset_index(drop=True)

# Display interactive table with row selection
event = st.dataframe(
    display_df,
    use_container_width=True,
    hide_index=True,
    height=400,
    on_select="rerun",
    selection_mode="single-row",
    column_config={
        "Coupon": st.column_config.NumberColumn(format="%.3f%%"),
        "Bid": st.column_config.NumberColumn(format="%.3f"),
        "Ask": st.column_config.NumberColumn(format="%.3f"),
    }
)

# Get selected bond
selected_isin = None
selected_row = None
if event and event.selection and event.selection.rows:
    row_idx = event.selection.rows[0]
    if row_idx < len(display_df) and "ISIN" in display_df.columns:
        selected_isin = display_df.iloc[row_idx]["ISIN"]
        # Get full bond data from instruments_df
        bond_mask = filtered_df[col_map["isin"]] == selected_isin
        if bond_mask.any():
            selected_row = filtered_df[bond_mask].iloc[0]

# ---------------------------------------------------------------------------
# Section C: Bond Drilldown
# ---------------------------------------------------------------------------
if selected_isin and selected_row is not None:
    st.markdown(f'<p class="section-header">Bond Details: {selected_isin}</p>', unsafe_allow_html=True)

    col_chart, col_details = st.columns([3, 2])

    # Right column: Bond detail card
    with col_details:
        # Fetch inventory for this specific bond
        bid_price = None
        ask_price = None
        bid_yield = None
        ask_yield = None

        if not inventory_df.empty:
            bond_inv = inventory_df[inventory_df["isin"] == selected_isin]
            if not bond_inv.empty:
                bid_price = bond_inv.iloc[0].get("best_bid")
                ask_price = bond_inv.iloc[0].get("best_ask")
                bid_yield = bond_inv.iloc[0].get("best_bid_yield")
                ask_yield = bond_inv.iloc[0].get("best_ask_yield")

        # Market data metrics
        m1, m2 = st.columns(2)
        with m1:
            st.metric("Bid", utils.format_price(bid_price))
        with m2:
            st.metric("Ask", utils.format_price(ask_price))

        m3, m4 = st.columns(2)
        with m3:
            st.metric("Bid Yield", utils.format_yield(bid_yield))
        with m4:
            st.metric("Ask Yield", utils.format_yield(ask_yield))

        m5, m6 = st.columns(2)
        with m5:
            st.metric("Spread", utils.spread_bps(bid_price, ask_price))
        with m6:
            coupon_val = selected_row.get(col_map.get("coupon", ""), None)
            st.metric("Coupon", utils.format_coupon(coupon_val))

        # Reference data
        st.markdown('<div class="detail-card">', unsafe_allow_html=True)
        detail_fields = [
            ("Issuer", "issuer_name"),
            ("CUSIP", "cusip"),
            ("ISIN", "isin"),
            ("Maturity", "maturity_date"),
            ("Sector", "sector"),
            ("Rating", "sp_rating"),
            ("Type", "security_type"),
            ("Coupon Type", "coupon_type"),
            ("Country", "country"),
            ("Currency", "currency"),
            ("Ticker", "ticker"),
        ]
        for label, key in detail_fields:
            if key in col_map:
                val = selected_row.get(col_map[key], "-")
                if key == "maturity_date":
                    val = utils.format_date(val)
                if val and str(val).lower() != "nan":
                    st.markdown(
                        f'<p class="detail-label">{label}</p>'
                        f'<p class="detail-value">{val}</p>',
                        unsafe_allow_html=True
                    )
        st.markdown('</div>', unsafe_allow_html=True)

    # Left column: Price history chart
    with col_chart:
        time_range = st.radio(
            "Price History",
            ["1M", "3M", "6M", "1Y"],
            horizontal=True,
            index=0,
        )
        days_map = {"1M": 30, "3M": 90, "6M": 180, "1Y": 365}
        days = days_map[time_range]

        try:
            price_df = load_price_history(api_key, selected_isin, days)

            if not price_df.empty and "timestamp" in price_df.columns:
                fig = make_subplots(specs=[[{"secondary_y": True}]])

                # Price line
                if "price" in price_df.columns:
                    fig.add_trace(
                        go.Scatter(
                            x=price_df["timestamp"],
                            y=price_df["price"],
                            name="Price",
                            line=dict(color="#4A90D9", width=2),
                            hovertemplate="Price: %{y:.3f}<extra></extra>",
                        ),
                        secondary_y=False,
                    )

                # Yield line
                yield_col = None
                for yc in ["yield_to_worst", "yield_to_maturity", "ytw", "ytm"]:
                    if yc in price_df.columns:
                        yield_col = yc
                        break

                if yield_col:
                    fig.add_trace(
                        go.Scatter(
                            x=price_df["timestamp"],
                            y=price_df[yield_col],
                            name="Yield",
                            line=dict(color="#FF8C42", width=2, dash="dot"),
                            hovertemplate="Yield: %{y:.2f}%<extra></extra>",
                        ),
                        secondary_y=True,
                    )

                fig.update_layout(
                    height=400,
                    margin=dict(l=0, r=0, t=10, b=0),
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font=dict(color="#808080", size=11),
                    legend=dict(
                        orientation="h",
                        yanchor="bottom",
                        y=1.02,
                        xanchor="right",
                        x=1,
                        font=dict(size=11),
                    ),
                    hovermode="x unified",
                )
                fig.update_xaxes(
                    gridcolor="#1A1F2B",
                    showgrid=True,
                    zeroline=False,
                )
                fig.update_yaxes(
                    title_text="Price",
                    gridcolor="#1A1F2B",
                    showgrid=True,
                    zeroline=False,
                    secondary_y=False,
                )
                fig.update_yaxes(
                    title_text="Yield (%)",
                    gridcolor="#1A1F2B",
                    showgrid=False,
                    zeroline=False,
                    secondary_y=True,
                )

                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No price history available for this bond in the selected time range.")
        except Exception as e:
            st.warning(f"Could not load price history: {e}")

    # -------------------------------------------------------------------
    # Section D: Order Submission
    # -------------------------------------------------------------------
    st.markdown(f'<p class="section-header">Submit Order</p>', unsafe_allow_html=True)

    with st.form("order_form", clear_on_submit=False):
        o1, o2, o3, o4, o5 = st.columns([2, 1, 1, 1, 1.5])

        with o1:
            order_isin = st.text_input("Instrument (ISIN)", value=selected_isin, disabled=True)

        with o2:
            order_side = st.radio("Side", ["buy", "sell"], horizontal=True)

        with o3:
            order_quantity = st.number_input("Quantity", min_value=1, value=1, step=1)

        with o4:
            order_type = st.selectbox("Order Type", ["limit", "market"])

        with o5:
            default_price = 0.0
            if order_side == "buy" and ask_price:
                try:
                    default_price = float(ask_price)
                except (ValueError, TypeError):
                    pass
            elif order_side == "sell" and bid_price:
                try:
                    default_price = float(bid_price)
                except (ValueError, TypeError):
                    pass
            order_price = st.number_input(
                "Limit Price",
                min_value=0.0,
                value=default_price,
                step=0.125,
                format="%.3f",
                disabled=(order_type == "market"),
            )

        submitted = st.form_submit_button("Submit Order", type="primary", use_container_width=True)

        if submitted:
            order_params = {
                "instrument_id": selected_isin,
                "side": order_side,
                "quantity": order_quantity,
                "type": order_type,
            }
            if order_type == "limit":
                order_params["limit_price"] = order_price

            try:
                with st.spinner("Submitting order..."):
                    result = moment_api.create_order(api_key, order_params)
                st.success(f"Order submitted successfully! Order ID: {result.get('id', result.get('order_id', 'N/A'))}")
                # Store for tracking
                if "recent_orders" not in st.session_state:
                    st.session_state.recent_orders = []
                st.session_state.recent_orders.insert(0, result)
            except Exception as e:
                error_msg = str(e)
                st.error(f"Order submission failed: {error_msg}")
                # Show the raw error for debugging
                try:
                    import json
                    if hasattr(e, "response") and e.response is not None:
                        st.code(json.dumps(e.response.json(), indent=2), language="json")
                except Exception:
                    pass


# ---------------------------------------------------------------------------
# Section E: Order Tracking
# ---------------------------------------------------------------------------
st.markdown(f'<p class="section-header">Order History</p>', unsafe_allow_html=True)

with st.expander("View Orders", expanded=False):
    col_refresh, _ = st.columns([1, 5])
    with col_refresh:
        refresh_orders = st.button("Refresh Orders")

    try:
        orders = moment_api.list_orders(api_key)
        if orders:
            order_records = []
            for o in orders:
                record = {
                    "Order ID": o.get("id", o.get("order_id", "")),
                    "Instrument": o.get("instrument_id", o.get("isin", "")),
                    "Side": o.get("side", ""),
                    "Quantity": o.get("quantity", ""),
                    "Price": o.get("limit_price", o.get("price", "")),
                    "Status": o.get("state", o.get("status", "")),
                    "Created": o.get("created_at", o.get("created", "")),
                }
                order_records.append(record)

            orders_df = pd.DataFrame(order_records)
            st.dataframe(
                orders_df,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "Price": st.column_config.NumberColumn(format="%.3f"),
                    "Status": st.column_config.TextColumn(),
                }
            )
        else:
            st.info("No orders found. Select a bond above and submit an order to get started.")
    except Exception as e:
        st.warning(f"Could not load orders: {e}")
