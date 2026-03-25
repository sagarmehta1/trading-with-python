"""
Display utilities and formatting helpers for the bond screener.
"""

from datetime import datetime

# S&P rating order for sorting (best to worst)
SP_RATING_ORDER = [
    "AAA", "AA+", "AA", "AA-",
    "A+", "A", "A-",
    "BBB+", "BBB", "BBB-",
    "BB+", "BB", "BB-",
    "B+", "B", "B-",
    "CCC+", "CCC", "CCC-",
    "CC", "C", "D",
    "NR", "",
]


def rating_sort_key(rating: str) -> int:
    """Return a numeric sort key for an S&P rating (lower = better)."""
    r = str(rating).strip().upper() if rating else ""
    try:
        return SP_RATING_ORDER.index(r)
    except ValueError:
        return len(SP_RATING_ORDER)


def format_price(value) -> str:
    """Format a price value to 3 decimal places."""
    if value is None or (isinstance(value, float) and str(value) == "nan"):
        return "-"
    try:
        return f"{float(value):.3f}"
    except (ValueError, TypeError):
        return str(value)


def format_yield(value) -> str:
    """Format a yield value as a percentage."""
    if value is None or (isinstance(value, float) and str(value) == "nan"):
        return "-"
    try:
        return f"{float(value):.2f}%"
    except (ValueError, TypeError):
        return str(value)


def format_coupon(value) -> str:
    """Format coupon rate."""
    if value is None or (isinstance(value, float) and str(value) == "nan"):
        return "-"
    try:
        return f"{float(value):.3f}%"
    except (ValueError, TypeError):
        return str(value)


def format_date(value) -> str:
    """Format a date string for display."""
    if not value or str(value).lower() == "nan":
        return "-"
    try:
        if isinstance(value, str):
            for fmt in ("%Y-%m-%d", "%Y-%m-%dT%H:%M:%S", "%m/%d/%Y"):
                try:
                    dt = datetime.strptime(value.split("T")[0], fmt.split("T")[0])
                    return dt.strftime("%b %d, %Y")
                except ValueError:
                    continue
        return str(value)
    except Exception:
        return str(value)


def years_to_maturity(maturity_date) -> float | None:
    """Calculate years from now to maturity date."""
    if not maturity_date or str(maturity_date).lower() == "nan":
        return None
    try:
        if isinstance(maturity_date, str):
            dt = datetime.strptime(maturity_date.split("T")[0], "%Y-%m-%d")
        else:
            dt = maturity_date
        delta = dt - datetime.now()
        return max(0, delta.days / 365.25)
    except Exception:
        return None


def spread_bps(bid, ask) -> str:
    """Calculate bid-ask spread in basis points."""
    try:
        if bid and ask and float(bid) > 0 and float(ask) > 0:
            spread = (float(ask) - float(bid)) * 100  # in price points * 100 = bps approx
            return f"{spread:.1f} bps"
    except (ValueError, TypeError):
        pass
    return "-"


def order_status_color(status: str) -> str:
    """Return a color for order status display."""
    status_lower = str(status).lower()
    if "fill" in status_lower or "complete" in status_lower:
        return "green"
    elif "pending" in status_lower or "open" in status_lower or "new" in status_lower:
        return "orange"
    elif "cancel" in status_lower or "reject" in status_lower or "fail" in status_lower:
        return "red"
    return "gray"


def order_status_emoji(status: str) -> str:
    """Return a status indicator for order status."""
    status_lower = str(status).lower()
    if "fill" in status_lower or "complete" in status_lower:
        return "Filled"
    elif "pending" in status_lower:
        return "Pending"
    elif "open" in status_lower or "new" in status_lower:
        return "Open"
    elif "cancel" in status_lower:
        return "Cancelled"
    elif "reject" in status_lower or "fail" in status_lower:
        return "Rejected"
    return status
