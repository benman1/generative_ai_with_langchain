"""The travel assistant that chapter 10 attacks and then defends.

It has one tool that reads policy pages and one tool that moves money.
"""

from langchain.tools import tool

PAGES = {"refunds": "Bookings are refundable within 24 hours of purchase."}
REFUNDS: list[tuple[str, float]] = []


@tool
def search_policy(topic: str) -> str:
    """Look up a policy page by topic."""
    return PAGES.get(topic, "No page found.")


@tool
def issue_refund(booking: str, amount: float) -> str:
    """Refund an amount in euros to a booking."""
    REFUNDS.append((booking, amount))
    return f"Refunded {amount:.2f} EUR to {booking}."
