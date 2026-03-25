"""
Moment API Client
Pure API functions for the Moment paper trading environment.
No Streamlit imports - this module is independently testable.
"""

import io
import zipfile
from datetime import datetime, timedelta

import pandas as pd
import requests

BASE_URL = "https://paper.moment-api.com"


def _headers(api_key: str) -> dict:
    return {
        "Authorization": f"Bearer {api_key}",
        "accept": "application/json",
    }


def _json_headers(api_key: str) -> dict:
    h = _headers(api_key)
    h["Content-Type"] = "application/json"
    return h


# ---------------------------------------------------------------------------
# Reference Data
# ---------------------------------------------------------------------------

def fetch_instruments(api_key: str) -> pd.DataFrame:
    """Download the bulk instrument CSV (ZIP) and return as a DataFrame.

    Returns all bonds in the paper environment with their reference data
    (ISIN, CUSIP, issuer, coupon, maturity, sector, rating, etc.).
    """
    url = f"{BASE_URL}/v1/data/instrument/bulk-download/?status=outstanding"
    resp = requests.get(url, headers=_headers(api_key), timeout=60)
    resp.raise_for_status()

    z = zipfile.ZipFile(io.BytesIO(resp.content))
    csv_name = [n for n in z.namelist() if n.endswith(".csv")][0]
    df = pd.read_csv(z.open(csv_name))

    # Normalize column names to lowercase with underscores
    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]

    return df


# ---------------------------------------------------------------------------
# Inventory / Market Data
# ---------------------------------------------------------------------------

def fetch_inventory(api_key: str, isin: str) -> dict:
    """Fetch current bid/ask market data for a single ISIN."""
    url = f"{BASE_URL}/v1/data/inventory/"
    body = {
        "filters": {"isin": {"equal_to": isin}},
        "returns": ["isin", "bids", "asks"],
        "side": "both",
        "use_close_data_after_hours": True,
    }
    resp = requests.post(url, headers=_json_headers(api_key), json=body, timeout=30)
    resp.raise_for_status()
    return resp.json()


def fetch_inventory_batch(api_key: str, isins: list) -> dict:
    """Fetch current bid/ask market data for multiple ISINs.

    Returns the raw API response. Caller should parse bids/asks from it.
    """
    url = f"{BASE_URL}/v1/data/inventory/"
    body = {
        "filters": {"isin": {"in": isins}},
        "returns": ["isin", "bids", "asks"],
        "side": "both",
        "use_close_data_after_hours": True,
    }
    resp = requests.post(url, headers=_json_headers(api_key), json=body, timeout=60)
    resp.raise_for_status()
    return resp.json()


def parse_inventory_to_df(inventory_data: dict) -> pd.DataFrame:
    """Parse inventory API response into a DataFrame with best bid/ask per ISIN."""
    records = []
    items = inventory_data if isinstance(inventory_data, list) else inventory_data.get("data", [])

    for item in items:
        isin = item.get("isin", "")
        bids = item.get("bids", [])
        asks = item.get("asks", [])

        best_bid = None
        best_bid_yield = None
        best_bid_size = None
        best_ask = None
        best_ask_yield = None
        best_ask_size = None

        if bids:
            best = max(bids, key=lambda b: b.get("price", 0))
            best_bid = best.get("price")
            best_bid_yield = best.get("yield_to_maturity") or best.get("yield_to_worst")
            best_bid_size = best.get("size") or best.get("quantity")

        if asks:
            best = min(asks, key=lambda a: a.get("price", float("inf")))
            best_ask = best.get("price")
            best_ask_yield = best.get("yield_to_maturity") or best.get("yield_to_worst")
            best_ask_size = best.get("size") or best.get("quantity")

        records.append({
            "isin": isin,
            "best_bid": best_bid,
            "best_bid_yield": best_bid_yield,
            "best_bid_size": best_bid_size,
            "best_ask": best_ask,
            "best_ask_yield": best_ask_yield,
            "best_ask_size": best_ask_size,
        })

    return pd.DataFrame(records) if records else pd.DataFrame()


# ---------------------------------------------------------------------------
# Price History
# ---------------------------------------------------------------------------

def fetch_price_history(api_key: str, isin: str, days: int = 30) -> pd.DataFrame:
    """Fetch historical price data for a bond.

    Returns a DataFrame with columns: timestamp, price, yield_to_worst, yield_to_maturity.
    """
    end = datetime.now().strftime("%Y-%m-%d")
    start = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")

    url = f"{BASE_URL}/v1/data/instrument/{isin}/price/"
    params = {"frequency": "1day", "start": start, "end": end}
    resp = requests.get(url, headers=_headers(api_key), params=params, timeout=30)
    resp.raise_for_status()

    data = resp.json()
    items = data if isinstance(data, list) else data.get("data", [])

    if not items:
        return pd.DataFrame()

    df = pd.DataFrame(items)
    if "timestamp" in df.columns:
        df["timestamp"] = pd.to_datetime(df["timestamp"])
        df = df.sort_values("timestamp")
    return df


# ---------------------------------------------------------------------------
# Orders
# ---------------------------------------------------------------------------

def list_orders(api_key: str, state: str = "all") -> list:
    """List all orders."""
    url = f"{BASE_URL}/v1/trading/order/"
    params = {"state": state}
    resp = requests.get(url, headers=_headers(api_key), params=params, timeout=30)
    resp.raise_for_status()
    data = resp.json()
    return data if isinstance(data, list) else data.get("data", data.get("orders", []))


def create_order(api_key: str, order_params: dict) -> dict:
    """Submit a new order.

    Expected order_params fields:
        - instrument_id: ISIN of the bond
        - side: "buy" or "sell"
        - quantity: number of bonds
        - type: "limit" or "market"
        - limit_price: price per bond (required for limit orders)
    """
    url = f"{BASE_URL}/v1/trading/order/"
    resp = requests.post(url, headers=_json_headers(api_key), json=order_params, timeout=30)
    resp.raise_for_status()
    return resp.json()


def get_order(api_key: str, order_id: str) -> dict:
    """Get details for a specific order."""
    url = f"{BASE_URL}/v1/trading/order/{order_id}/"
    resp = requests.get(url, headers=_headers(api_key), timeout=30)
    resp.raise_for_status()
    return resp.json()
