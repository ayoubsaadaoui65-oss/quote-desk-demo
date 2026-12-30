from typing import TypedDict

from models import QuoteRequest


class QuoteState(TypedDict):
    message: str
    customer_id: str
    request: QuoteRequest | None
    missing: list[str]
    price: float | None
    draft: str
    approved: bool